"""ROS 2 node: drive the cat with the arrow keys.

``teleop_twist_keyboard`` is bound to ``i``/``j``/``k``/``l``, so this is a
purpose-built node for the arrow keys. The decoding itself lives in
:mod:`robot_cat_teleop.keys`.

Because keyboards send an autorepeat stream rather than a held-down signal,
"key is held" is inferred from how recently the last repeat arrived: the
commanded velocity decays to zero shortly after the key is released.
"""

from __future__ import annotations

import atexit
import os
import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Empty, Float64, Float64MultiArray, String

from .autonomy import AUTONOMOUS_BEHAVIOURS, RobotPose
from .brain import BrainAction, BrainPlan, PlanSequence
from .behaviors import (
    BehaviourArbiter,
    F002,
    F005,
    F006,
    F007,
    F011,
    F018,
    F028,
    SPECS,
)
from .camera_view import CameraController
from .head import HeadParams, HeadState
from .keys import (
    BEHAVIOUR_PAW,
    BEHAVIOUR_PATROL,
    BEHAVIOUR_ROOM_MEOW,
    BEHAVIOUR_SULK,
    BEHAVIOUR_TAIL_CHASE,
    BEHAVIOUR_WALL,
    BEHAVIOUR_ZOOMIES,
    LIE_DOWN,
    MEOW,
    QUIT,
    STRETCH,
    TAIL_STEP,
    decode_keys,
)
from .meow import Meower
from .tail import TailParams, TailState

HELP = """
robot cat teleop
----------------
  up / down     walk forwards / backwards
  left / right  turn left / right
  w / s         look up / down
  a / d         look left / right
  space         tail one step - reverses at each end
  trackpad       drag: pan; Shift+drag: orbit; 2 fingers: zoom
  m             meow
  x             stretch
  p             lie down / stand up
  1             suspicious wall (F007)
  2             give paw (F018)
  3             chase tail (F006)
  4             sulk and walk away (F002)
  5             zoomies between rooms (F005)
  6             patrol the apartment (F028)
  7             enter, meow once and leave (F011)
  q or Ctrl-C   quit

Hold a key to keep moving. Keep this terminal focused.
"""

class KeyboardTeleop(Node):
    def __init__(self) -> None:
        super().__init__("keyboard_teleop")

        # Just inside what the gait can deliver (0.16 m/s, 1.13 rad/s for the
        # default geometry) so a held key produces steady motion rather than a
        # saturated command.
        self.declare_parameter("linear_speed", 0.5)
        self.declare_parameter("angular_speed", 1.0)
        self.declare_parameter("publish_rate", 20.0)
        self.declare_parameter("key_hold_timeout", 0.25)

        # --- head (W/A/S/D) tunables - see robot_cat_teleop.head for why a
        # velocity filter rather than a direct angle makes this look alive.
        self.declare_parameter("head_pan_range", [-0.6, 0.6])
        self.declare_parameter("head_tilt_range", [-0.3, 0.5])
        self.declare_parameter("head_max_rate", 1.4)
        self.declare_parameter("head_velocity_tau", 0.12)
        self.declare_parameter("head_command_topic", "/head_position_controller/commands")

        # --- tail (space) tunables - see robot_cat_teleop.tail.
        self.declare_parameter("tail_range", [-1.2, 0.9])
        self.declare_parameter("tail_step", 0.3)
        self.declare_parameter("tail_tau", 0.10)
        # Autorepeat fires ~30 times a second while space is held, which would
        # otherwise blur the whole sweep into a flap. One step per interval
        # turns a held key into a steady sweep and leaves a tap as one step.
        self.declare_parameter("tail_press_interval", 0.18)
        self.declare_parameter("tail_command_topic", "/tail_position_controller/commands")
        self.declare_parameter("stretch_topic", "/stretch")
        self.declare_parameter("lie_down_topic", "/lie_down")
        self.declare_parameter("behaviour_paw_topic", "/behaviour/paw")
        self.declare_parameter("brain_plan_topic", "/cat/brain/plan")
        # Zero in the simulator means repeatable demos.  The arbiter still
        # implements the spreadsheet cooldowns; hardware can set this to 1.
        self.declare_parameter("behaviour_cooldown_scale", 0.0)

        self._lin = float(self.get_parameter("linear_speed").value)
        self._ang = float(self.get_parameter("angular_speed").value)
        self._hold = float(self.get_parameter("key_hold_timeout").value)
        rate = float(self.get_parameter("publish_rate").value)

        pan_lower, pan_upper = self.get_parameter("head_pan_range").value
        tilt_lower, tilt_upper = self.get_parameter("head_tilt_range").value
        self._head = HeadState(
            HeadParams(
                pan_lower=float(pan_lower),
                pan_upper=float(pan_upper),
                tilt_lower=float(tilt_lower),
                tilt_upper=float(tilt_upper),
                max_rate=self._f("head_max_rate"),
                velocity_tau=self._f("head_velocity_tau"),
            )
        )

        tail_min, tail_max = self.get_parameter("tail_range").value
        self._tail = TailState(
            TailParams(
                min_angle=float(tail_min),
                max_angle=float(tail_max),
                step=self._f("tail_step"),
                tau=self._f("tail_tau"),
            )
        )
        self._tail_interval = self._f("tail_press_interval")
        self._last_tail_press = 0.0

        self._pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self._head_pub = self.create_publisher(
            Float64MultiArray, self.get_parameter("head_command_topic").value, 10
        )
        self._tail_pub = self.create_publisher(
            Float64MultiArray, self.get_parameter("tail_command_topic").value, 10
        )
        self._stretch_pub = self.create_publisher(
            Empty, self.get_parameter("stretch_topic").value, 10
        )
        self._lie_down_pub = self.create_publisher(
            Empty, self.get_parameter("lie_down_topic").value, 10
        )
        self._paw_pub = self.create_publisher(
            Float64, self.get_parameter("behaviour_paw_topic").value, 10
        )
        self._brain_sub = self.create_subscription(
            String,
            self.get_parameter("brain_plan_topic").value,
            self._receive_brain_plan,
            10,
        )
        self._behaviour = BehaviourArbiter(
            cooldown_scale=self._f("behaviour_cooldown_scale")
        )
        self._brain = PlanSequence()
        self._lying = False
        self._pressed: dict[str, float] = {}
        self._quit = False
        self._last_tick = self._now()
        self._timer = self.create_timer(1.0 / rate, self._tick)
        self._camera = CameraController()
        # Explicitly release any follow / head-camera state left by an older
        # teleop process. The viewport now belongs entirely to the GUI mouse.
        self._camera.release()
        self._camera.ensure_pose_tracking()
        self._meower = Meower()

    def _f(self, name: str) -> float:
        return float(self.get_parameter(name).value)

    def note_key(self, key: str) -> None:
        self.interrupt_for_manual_control()
        self._pressed[key] = self._now()

    def step_tail(self) -> None:
        """One space press. Ignored if it lands inside the repeat interval."""
        self.interrupt_for_manual_control()
        now = self._now()
        if now - self._last_tail_press < self._tail_interval:
            return
        self._last_tail_press = now
        self._tail.press()

    def meow(self) -> None:
        if not self._meower.available:
            print("no audio player found - cannot meow")
            return
        if self._meower.meow(self._now()):
            print("meow: miau!")

    def stretch(self) -> None:
        """Ask the gait node to stretch. It owns the legs; we only request.

        No rate limiting here - the gait node ignores a retrigger while a
        stretch is already running, which is the right place for that
        decision since only it knows when the pose has finished."""
        self._stretch_pub.publish(Empty())

    def toggle_lie_down(self) -> None:
        """Ask the gait node to toggle lying down / standing up."""
        self.interrupt_for_manual_control()
        self.set_posture("standing" if self._lying else "lying")

    def set_posture(self, posture: str) -> bool:
        """Set, rather than blindly toggle, the remembered posture."""
        want_lying = posture == "lying"
        if posture not in ("lying", "standing"):
            return False
        if want_lying == self._lying:
            return False
        self._lie_down_pub.publish(Empty())
        self._lying = want_lying
        return True

    def trigger_behaviour(self, behaviour: str) -> bool:
        now = self._now()
        pose = self._robot_pose() if behaviour in AUTONOMOUS_BEHAVIOURS else None
        if behaviour in AUTONOMOUS_BEHAVIOURS and pose is None:
            print("behaviour unavailable: waiting for Gazebo position")
            return False
        if self._behaviour.trigger(behaviour, now, pose=pose):
            print(f"behaviour: {behaviour} - {SPECS[behaviour].name}")
            return True
        else:
            print(f"behaviour unavailable: {SPECS[behaviour].name}")
            return False

    def cancel_behaviour(self) -> None:
        if self._behaviour.cancel(self._now()):
            print("behaviour interrupted - manual control")

    def interrupt_for_manual_control(self) -> None:
        brain_was_active = self._brain.cancel()
        behaviour_was_active = self._behaviour.cancel(self._now())
        if brain_was_active:
            print("AI plan interrupted - manual control")
        elif behaviour_was_active:
            print("behaviour interrupted - manual control")

    def _receive_brain_plan(self, message: String) -> None:
        try:
            plan = BrainPlan.from_json(message.data)
        except ValueError as exc:
            print(f"AI plan rejected: {exc}")
            return
        self._behaviour.cancel(self._now())
        self._pressed.clear()
        self._brain.load(plan)
        if plan.actions:
            summary = " -> ".join(action.skill for action in plan.actions)
            print(f"AI plan accepted: {summary}")
        else:
            print(f"AI: {plan.reply}")

    def _start_brain_action(self, action: BrainAction, now: float) -> None:
        behaviours = {
            "suspicious_wall": F007,
            "give_paw": F018,
            "chase_tail": F006,
            "sulk": F002,
            "zoomies": F005,
            "patrol": F028,
            "visit_room": F011,
        }
        if action.skill == "stop":
            self._behaviour.cancel(now)
            self._brain.cancel()
            self._pressed.clear()
            self.publish_stop()
            print("AI: stop")
            return
        if action.skill in behaviours:
            started = self.trigger_behaviour(behaviours[action.skill])
            self._brain.started(now, wait_for_behaviour=started)
            return
        if action.skill == "meow":
            self.meow()
            self._brain.started(now, duration=0.25)
            return
        if action.skill == "stretch":
            self.stretch()
            self._brain.started(now, duration=5.0)
            return
        if action.skill == "set_posture":
            self.set_posture(action.argument)
            self._brain.started(now, duration=3.0)
            return
        if action.skill == "tail":
            targets = {
                "up": self._tail.params.max_angle,
                "down": self._tail.params.min_angle,
                "center": 0.0,
            }
            self._tail.set_target(targets[action.argument])
            self._brain.started(now, duration=0.6)
            return
        # move, turn and look are interpreted continuously in _tick.
        self._brain.started(now, duration=action.seconds)

    def _advance_brain(self, now: float) -> None:
        action = self._brain.advance(now, self._behaviour.active is not None)
        if action is not None:
            self._start_brain_action(action, now)

    def shutdown_camera(self) -> None:
        try:
            self._camera.shutdown()
        except Exception:
            pass

    def request_quit(self) -> None:
        self._quit = True

    @property
    def quit_requested(self) -> bool:
        return self._quit

    def _now(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _robot_pose(self) -> RobotPose | None:
        tracked = self._camera.model_pose
        if tracked is None:
            return None
        return RobotPose.from_quaternion(tracked[0], tracked[1])

    def _held(self, key: str) -> bool:
        last = self._pressed.get(key)
        return last is not None and (self._now() - last) < self._hold

    def _tick(self) -> None:
        now = self._now()
        dt = now - self._last_tick
        self._last_tick = now
        # Guard against a zero or absurd dt on the first tick or a sim-time
        # jump, same reasoning as gait_controller._tick.
        if dt <= 0.0 or dt > 0.5:
            dt = 1.0 / float(self.get_parameter("publish_rate").value)

        self._advance_brain(now)
        behaviour = self._behaviour.step(now, dt, pose=self._robot_pose())
        brain_action = self._brain.current
        twist = Twist()
        if behaviour is not None:
            twist.linear.x = behaviour.vx
            twist.angular.z = behaviour.wz
        elif brain_action is not None and brain_action.skill == "move":
            direction = 1.0 if brain_action.argument == "forward" else -1.0
            twist.linear.x = direction * self._lin
        elif brain_action is not None and brain_action.skill == "turn":
            direction = 1.0 if brain_action.argument == "left" else -1.0
            twist.angular.z = direction * self._ang
        else:
            if self._held("up"):
                twist.linear.x = self._lin
            elif self._held("down"):
                twist.linear.x = -self._lin
            if self._held("left"):
                twist.angular.z = self._ang
            elif self._held("right"):
                twist.angular.z = -self._ang
        self._pub.publish(twist)

        pan_dir = 0.0
        if self._held("head_left"):
            pan_dir = 1.0
        elif self._held("head_right"):
            pan_dir = -1.0
        tilt_dir = 0.0
        if self._held("head_up"):
            tilt_dir = 1.0
        elif self._held("head_down"):
            tilt_dir = -1.0

        if (
            behaviour is None
            and brain_action is not None
            and brain_action.skill == "look"
        ):
            if brain_action.argument == "left":
                pan_dir, tilt_dir = 1.0, 0.0
            elif brain_action.argument == "right":
                pan_dir, tilt_dir = -1.0, 0.0
            elif brain_action.argument == "up":
                pan_dir, tilt_dir = 0.0, 1.0
            elif brain_action.argument == "down":
                pan_dir, tilt_dir = 0.0, -1.0
            else:
                pan_dir = (
                    0.0
                    if abs(self._head.pan) < 0.03
                    else (-1.0 if self._head.pan > 0 else 1.0)
                )
                tilt_dir = (
                    0.0
                    if abs(self._head.tilt) < 0.03
                    else (-1.0 if self._head.tilt > 0 else 1.0)
                )

        if behaviour is not None:
            pan, tilt = behaviour.head_pan, behaviour.head_tilt
            self._head.adopt(pan, tilt)
        else:
            pan, tilt = self._head.step(dt, pan_dir, tilt_dir)
        head_msg = Float64MultiArray()
        head_msg.data = [pan, tilt]
        self._head_pub.publish(head_msg)

        tail_msg = Float64MultiArray()
        if behaviour is not None:
            tail = behaviour.tail
            self._tail.adopt(tail)
        else:
            tail = self._tail.step(dt)
        tail_msg.data = [tail]
        self._tail_pub.publish(tail_msg)

        paw_msg = Float64()
        paw_msg.data = behaviour.paw if behaviour is not None else -1.0
        self._paw_pub.publish(paw_msg)
        if behaviour is not None and behaviour.meow:
            self.meow()

    def publish_stop(self) -> None:
        self._pub.publish(Twist())


def _pump(node: KeyboardTeleop, fd: int, carry: bytes) -> bytes:
    """Drain the terminal once and apply whatever keys arrived.

    Reads the raw descriptor rather than ``sys.stdin``: see the note in
    :mod:`robot_cat_teleop.keys` about buffering swallowing escape sequences.

    Returns the trailing partial escape sequence, to be passed back in on the
    next call.
    """
    if not select.select([fd], [], [], 0.0)[0]:
        return carry

    try:
        chunk = os.read(fd, 4096)
    except (BlockingIOError, InterruptedError):
        return carry
    if not chunk:
        return carry

    events, leftover = decode_keys(carry + chunk)
    for event in events:
        if event == QUIT:
            node.request_quit()
        elif event == BEHAVIOUR_WALL:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F007)
        elif event == BEHAVIOUR_PAW:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F018)
        elif event == BEHAVIOUR_TAIL_CHASE:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F006)
        elif event == BEHAVIOUR_SULK:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F002)
        elif event == BEHAVIOUR_ZOOMIES:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F005)
        elif event == BEHAVIOUR_PATROL:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F028)
        elif event == BEHAVIOUR_ROOM_MEOW:
            node.interrupt_for_manual_control()
            node.trigger_behaviour(F011)
        elif event == TAIL_STEP:
            node.step_tail()
        elif event == MEOW:
            node.interrupt_for_manual_control()
            node.meow()
        elif event == STRETCH:
            node.interrupt_for_manual_control()
            node.stretch()
        elif event == LIE_DOWN:
            node.toggle_lie_down()
        else:
            node.note_key(event)
    return leftover


def main(args: list[str] | None = None) -> None:
    if not sys.stdin.isatty():
        print(
            "keyboard_teleop needs an interactive terminal (stdin is not a tty).\n"
            "Run it directly in a terminal, not from a launch file.",
            file=sys.stderr,
        )
        return

    rclpy.init(args=args)
    node = KeyboardTeleop()

    fd = sys.stdin.fileno()
    settings = termios.tcgetattr(fd)

    def restore() -> None:
        termios.tcsetattr(fd, termios.TCSADRAIN, settings)

    # Belt and braces: a crash between here and the finally block would
    # otherwise leave the shell in raw mode with no echo.
    atexit.register(restore)

    print(HELP)
    try:
        tty.setcbreak(fd)
        carry = b""
        while rclpy.ok() and not node.quit_requested:
            carry = _pump(node, fd, carry)
            rclpy.spin_once(node, timeout_sec=0.01)
    except KeyboardInterrupt:
        pass
    finally:
        restore()
        atexit.unregister(restore)
        try:
            node.publish_stop()   # do not leave the cat walking
        except Exception:
            pass
        node.shutdown_camera()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
        print("\nteleop stopped, cat halted.")


if __name__ == "__main__":
    main()
