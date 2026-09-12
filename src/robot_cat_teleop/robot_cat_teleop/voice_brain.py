"""ROS 2 bridge from local speech + local LLM to validated cat plans."""

from __future__ import annotations

import argparse
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

from .brain import BrainPlan, OllamaPlanner, make_plan


DEFAULT_PLAN_TOPIC = "/cat/brain/plan"
DEFAULT_TEXT_TOPIC = "/cat/brain/text"


class SpeechCommandSource:
    """Follow the command file written by whisper.cpp's microphone helper."""

    def __init__(
        self,
        model: Path,
        wake_word: str = "kocie",
        executable: str | None = None,
    ) -> None:
        self.model = Path(model)
        self.wake_word = wake_word
        self.executable = (
            executable
            or os.getenv("WHISPER_COMMAND")
            or shutil.which("whisper-command")
            or ""
        )
        self._process: subprocess.Popen | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._temporary: tempfile.TemporaryDirectory | None = None

    @property
    def available(self) -> bool:
        return bool(self.executable) and self.model.is_file()

    def command(self, output: Path) -> list[str]:
        if not self.available:
            raise RuntimeError("whisper-command or its model is unavailable")
        return [
            self.executable,
            "--model",
            str(self.model),
            "--language",
            "pl",
            "--prompt",
            self.wake_word,
            "--prompt-ms",
            "2500",
            "--command-ms",
            "6000",
            "--max-tokens",
            "48",
            "--threads",
            "4",
            "--context",
            "Kocie, patroluj mieszkanie. Kocie, daj łapę. Kocie, chodź do salonu.",
            "--file",
            str(output),
        ]

    def start(self, on_command) -> None:
        if self._process is not None:
            return
        if not self.available:
            raise RuntimeError(
                f"speech unavailable: executable={self.executable!r}, model={self.model}"
            )
        self._temporary = tempfile.TemporaryDirectory(prefix="robot-cat-voice-")
        output = Path(self._temporary.name) / "commands.txt"
        self._process = subprocess.Popen(
            self.command(output),
            stdout=subprocess.DEVNULL,
            stderr=None,
        )
        self._thread = threading.Thread(
            target=self._follow, args=(output, on_command), daemon=True
        )
        self._thread.start()

    def _follow(self, output: Path, on_command) -> None:
        stream = None
        try:
            while not self._stop.wait(0.1):
                if stream is None and output.exists():
                    stream = output.open("r", encoding="utf-8")
                if stream is not None:
                    while True:
                        line = stream.readline()
                        if not line:
                            break
                        command = line.strip()
                        if command:
                            on_command(command)
                if self._process is not None and self._process.poll() is not None:
                    break
        finally:
            if stream is not None:
                stream.close()

    def stop(self) -> None:
        self._stop.set()
        process = self._process
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=2.0)
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        if self._temporary is not None:
            self._temporary.cleanup()
        self._process = None


class VoiceBrain(Node):
    """Plan spoken or text commands without ever touching motor topics."""

    def __init__(
        self,
        *,
        planner: OllamaPlanner | None = None,
        speech: SpeechCommandSource | None = None,
    ) -> None:
        super().__init__("voice_brain")
        self._planner = planner or OllamaPlanner()
        self._speech = speech
        self._incoming: queue.Queue[str | None] = queue.Queue()
        self._planned: queue.Queue[tuple[str, BrainPlan]] = queue.Queue()
        self._plan_pub = self.create_publisher(String, DEFAULT_PLAN_TOPIC, 10)
        self._text_sub = self.create_subscription(
            String, DEFAULT_TEXT_TOPIC, lambda msg: self.enqueue(msg.data), 10
        )
        self._publish_timer = self.create_timer(0.05, self._publish_ready)
        self._worker = threading.Thread(target=self._plan_loop, daemon=True)
        self._worker.start()

        if self._speech is not None:
            self._speech.start(self.enqueue)

    def enqueue(self, text: str) -> None:
        cleaned = " ".join(text.strip().split())
        if cleaned:
            print(f"\n🐈 Usłyszałam: {cleaned}")
            self._incoming.put(cleaned)

    def _plan_loop(self) -> None:
        while True:
            text = self._incoming.get()
            if text is None:
                return
            plan = make_plan(text, self._planner)
            self._planned.put((text, plan))

    def _publish_ready(self) -> None:
        while True:
            try:
                _, plan = self._planned.get_nowait()
            except queue.Empty:
                return
            message = String()
            message.data = plan.to_json()
            self._plan_pub.publish(message)
            skills = ", ".join(action.skill for action in plan.actions) or "brak ruchu"
            print(f"🧠 {plan.reply}  [{skills}] ({plan.source})")

    def shutdown(self) -> None:
        if self._speech is not None:
            self._speech.stop()
        self._incoming.put(None)
        self._worker.join(timeout=2.0)


def _arguments(argv: list[str]) -> tuple[argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(description="Local voice and AI brain for robot cat")
    parser.add_argument(
        "--model", default=os.getenv("ROBOT_CAT_BRAIN_MODEL", "qwen3:1.7b")
    )
    parser.add_argument(
        "--whisper-model", default=os.getenv("ROBOT_CAT_WHISPER_MODEL", "")
    )
    parser.add_argument("--wake-word", default="kocie")
    parser.add_argument("--no-voice", action="store_true")
    parser.add_argument("--text", help="plan one text command after startup")
    return parser.parse_known_args(argv)


def main(args: list[str] | None = None) -> None:
    parsed, ros_args = _arguments(list(sys.argv[1:] if args is None else args))
    speech = None
    if not parsed.no_voice:
        if not parsed.whisper_model:
            raise SystemExit("ROBOT_CAT_WHISPER_MODEL or --whisper-model is required")
        speech = SpeechCommandSource(Path(parsed.whisper_model), parsed.wake_word)

    rclpy.init(args=ros_args)
    node = VoiceBrain(planner=OllamaPlanner(model=parsed.model), speech=speech)
    if parsed.text:
        node.enqueue(parsed.text)

    print("\nrobot cat AI brain")
    print("------------------")
    if speech is not None:
        print(f"Powiedz: „{parsed.wake_word}, ...”")
    print("Ctrl-C kończy pracę mózgu. Ruch nadal można przerwać klawiaturą.")
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
