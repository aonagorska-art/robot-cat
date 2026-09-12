"""Deterministic behaviour timelines for the robot cat.

The spreadsheet is the product specification; this module is the small,
ROS-free arbiter which turns a selected function into body, head, tail and
front-paw targets.  Keeping it ROS-free makes the timing and interruption
rules cheap to test before trusting them to a physical robot.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .autonomy import (
    AUTONOMOUS_BEHAVIOURS,
    F005,
    F011,
    F028,
    AutonomousRoute,
    RobotPose,
)


F002 = "F002"  # sulk
F006 = "F006"  # chase tail
F007 = "F007"  # suspicious wall
F018 = "F018"  # give paw


@dataclass(frozen=True)
class BehaviourSpec:
    name: str
    duration: float
    priority: int
    cooldown: float


SPECS = {
    F002: BehaviourSpec("obrażanie się", 4.2, 2, 20.0),
    F005: BehaviourSpec("zoomies", 35.0, 1, 1800.0),
    F006: BehaviourSpec("gonienie ogona", 5.5, 1, 3600.0),
    F007: BehaviourSpec("podejrzana ściana", 15.0, 1, 7200.0),
    F011: BehaviourSpec("miau i wyjście", 70.0, 1, 7200.0),
    F018: BehaviourSpec("dawanie łapy", 5.2, 2, 5.0),
    F028: BehaviourSpec("patrol mieszkania", 300.0, 1, 1800.0),
}


@dataclass(frozen=True)
class BehaviourOutput:
    vx: float = 0.0
    wz: float = 0.0
    head_pan: float = 0.0
    head_tilt: float = 0.0
    tail: float = 0.9
    # Negative means "gait owns the legs".  Zero is meaningful for F018: it
    # reserves the neutral stance before the paw starts rising.
    paw: float = -1.0
    meow: bool = False


def _smoothstep(value: float) -> float:
    value = min(1.0, max(0.0, value))
    return value * value * (3.0 - 2.0 * value)


def _pulse(elapsed: float, start: float, rise: float, hold: float, fall: float) -> float:
    local = elapsed - start
    if local <= 0.0:
        return 0.0
    if local < rise:
        return _smoothstep(local / rise)
    local -= rise
    if local < hold:
        return 1.0
    local -= hold
    if local < fall:
        return _smoothstep(1.0 - local / fall)
    return 0.0


class BehaviourArbiter:
    """Run at most one behaviour, with priority, cooldown and interruption."""

    def __init__(self, cooldown_scale: float = 1.0) -> None:
        self.cooldown_scale = max(0.0, cooldown_scale)
        self.active: str | None = None
        self.started_at = 0.0
        self._last_finished: dict[str, float] = {}
        self._fired: set[str] = set()
        self._route: AutonomousRoute | None = None

    def trigger(
        self, behaviour: str, now: float, pose: RobotPose | None = None
    ) -> bool:
        if behaviour not in SPECS:
            raise ValueError(f"unknown behaviour: {behaviour}")
        if behaviour in AUTONOMOUS_BEHAVIOURS and pose is None:
            return False
        spec = SPECS[behaviour]
        last = self._last_finished.get(behaviour)
        if last is not None and now - last < spec.cooldown * self.cooldown_scale:
            return False
        if self.active is not None and SPECS[self.active].priority > spec.priority:
            return False
        route = (
            AutonomousRoute(behaviour, pose, now)
            if behaviour in AUTONOMOUS_BEHAVIOURS and pose is not None
            else None
        )
        if self.active is not None:
            self.cancel(now)
        self.active = behaviour
        self.started_at = now
        self._fired.clear()
        self._route = route
        return True

    def cancel(self, now: float) -> bool:
        if self.active is None:
            return False
        self._last_finished[self.active] = now
        self.active = None
        self._fired.clear()
        self._route = None
        return True

    def _once(self, marker: str, elapsed: float, at: float, dt: float) -> bool:
        if marker in self._fired or not (at <= elapsed < at + max(dt, 0.08)):
            return False
        self._fired.add(marker)
        return True

    def step(
        self, now: float, dt: float, pose: RobotPose | None = None
    ) -> BehaviourOutput | None:
        if self.active is None:
            return None
        behaviour = self.active
        elapsed = max(0.0, now - self.started_at)
        if elapsed >= SPECS[behaviour].duration:
            self.cancel(now)
            return None

        if behaviour in AUTONOMOUS_BEHAVIOURS:
            if self._route is None:
                self.cancel(now)
                return None
            command = self._route.step(pose, now, dt)
            if command.done:
                self.cancel(now)
                return None
            return BehaviourOutput(
                vx=command.vx,
                wz=command.wz,
                head_pan=command.head_pan,
                head_tilt=command.head_tilt,
                tail=command.tail,
                meow=command.meow,
            )

        if behaviour == F007:
            # Twelve seconds of unsettling stillness, then a questioning meow
            # and a short, dignified exit.
            if elapsed < 12.0:
                return BehaviourOutput(head_pan=0.48, head_tilt=0.10, tail=0.35)
            return BehaviourOutput(
                vx=0.28 if elapsed >= 12.5 else 0.0,
                wz=-0.35 if 12.2 <= elapsed < 13.0 else 0.0,
                head_pan=0.20,
                tail=0.55,
                meow=self._once("wall-meow", elapsed, 12.0, dt),
            )

        if behaviour == F018:
            # Settle first, lift the left front paw, hold it long enough for a
            # human to respond, then put it down gently.
            paw = _pulse(elapsed, start=0.8, rise=1.2, hold=1.3, fall=1.1)
            return BehaviourOutput(
                head_tilt=0.16,
                head_pan=-0.05,
                tail=0.72,
                paw=paw,
                meow=self._once("paw-meow", elapsed, 0.45, dt),
            )

        if behaviour == F006:
            # Rotate, watch the tail and reverse the gaze halfway around.  A
            # sine keeps the head/tail continuous instead of snapping sides.
            phase = elapsed * 2.0 * math.pi / 2.2
            return BehaviourOutput(
                wz=0.78,
                head_pan=0.48 * math.sin(phase),
                head_tilt=-0.06,
                tail=0.78 * math.sin(phase - 0.7),
                meow=self._once("chase-meow", elapsed, 2.3, dt),
            )

        # F002: turn the face away, grumble, rotate the body and leave about
        # 0.6 m.  The simulator reuses the meow clip until a separate mrr clip
        # is recorded.
        if elapsed < 1.2:
            return BehaviourOutput(
                head_pan=0.55,
                head_tilt=-0.20,
                tail=-0.45,
                meow=self._once("sulk-mrr", elapsed, 0.65, dt),
            )
        if elapsed < 2.0:
            return BehaviourOutput(wz=-0.75, head_pan=0.35, head_tilt=-0.18, tail=-0.5)
        return BehaviourOutput(vx=0.30, head_pan=0.18, head_tilt=-0.12, tail=-0.35)
