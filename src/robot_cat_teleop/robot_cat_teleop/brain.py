"""Safe planning boundary between a language model and the robot.

The language model never publishes joint positions or velocities.  It may
only choose from this small catalogue of skills; :mod:`keyboard_teleop`
validates the resulting plan again and executes it through the same tested
controllers used by the keyboard.  This is the important safety boundary:
the model can compose behaviours, but it cannot invent a new motor command.
"""

from __future__ import annotations

import json
import re
import unicodedata
import urllib.error
import urllib.request
from collections import deque
from dataclasses import asdict, dataclass
from typing import Any


MODEL = "qwen3:1.7b"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MAX_ACTIONS = 8

FIXED_SKILLS = frozenset(
    {
        "stop",
        "meow",
        "stretch",
        "suspicious_wall",
        "give_paw",
        "chase_tail",
        "sulk",
        "zoomies",
        "patrol",
        "visit_room",
    }
)
TIMED_SKILLS = frozenset({"move", "turn", "look"})
PARAMETER_SKILLS = frozenset({"tail", "set_posture"})
SKILLS = tuple(sorted(FIXED_SKILLS | TIMED_SKILLS | PARAMETER_SKILLS))

ARGUMENTS = (
    "",
    "forward",
    "backward",
    "left",
    "right",
    "up",
    "down",
    "center",
    "lying",
    "standing",
)

VALID_ARGUMENTS = {
    **{skill: {""} for skill in FIXED_SKILLS},
    "move": {"forward", "backward"},
    "turn": {"left", "right"},
    "look": {"left", "right", "up", "down", "center"},
    "tail": {"up", "down", "center"},
    "set_posture": {"lying", "standing"},
}


PLAN_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "reply": {"type": "string", "maxLength": 160},
        "actions": {
            "type": "array",
            "maxItems": MAX_ACTIONS,
            "items": {
                "oneOf": [
                    {
                        "type": "object",
                        "properties": {
                            "skill": {"type": "string", "enum": sorted(FIXED_SKILLS)},
                            "argument": {"type": "string", "const": ""},
                            "seconds": {"type": "number", "const": 0.0},
                        },
                        "required": ["skill", "argument", "seconds"],
                        "additionalProperties": False,
                    },
                    *[
                        {
                            "type": "object",
                            "properties": {
                                "skill": {"type": "string", "const": skill},
                                "argument": {
                                    "type": "string",
                                    "enum": sorted(VALID_ARGUMENTS[skill]),
                                },
                                "seconds": {
                                    "type": "number",
                                    "minimum": 0.2,
                                    "maximum": 3.0,
                                },
                            },
                            "required": ["skill", "argument", "seconds"],
                            "additionalProperties": False,
                        }
                        for skill in sorted(TIMED_SKILLS)
                    ],
                    *[
                        {
                            "type": "object",
                            "properties": {
                                "skill": {"type": "string", "const": skill},
                                "argument": {
                                    "type": "string",
                                    "enum": sorted(VALID_ARGUMENTS[skill]),
                                },
                                "seconds": {"type": "number", "const": 0.0},
                            },
                            "required": ["skill", "argument", "seconds"],
                            "additionalProperties": False,
                        }
                        for skill in sorted(PARAMETER_SKILLS)
                    ],
                ]
            },
        },
    },
    "required": ["reply", "actions"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """Jesteś planistą bezpiecznego kota-robota. Odpowiadasz po polsku.
Zamień polecenie człowieka na krótki plan z dozwolonych umiejętności.
Zachowaj wszystkie wyraźnie wymienione czynności i ich kolejność.

Umiejętności:
- stop: natychmiast zatrzymaj wszystko
- move(forward|backward, 0.2..3.0 s): krótki ruch ręczny
- turn(left|right, 0.2..3.0 s): krótki obrót
- look(left|right|up|down|center, 0.2..3.0 s): ruch głowy
- tail(up|down|center): ustaw ogon
- set_posture(lying|standing): połóż się albo wstań
- meow, stretch, suspicious_wall, give_paw, chase_tail, sulk
- zoomies: szybki bezpieczny rajd do drugiego pokoju
- patrol: pełny obchód mieszkania
- visit_room: wejście do drugiego pokoju, miauknięcie i powrót

Dla umiejętności bez argumentu wpisz argument="" i seconds=0.
Dla tail oraz set_posture wpisz seconds=0.
Nie twórz nazw spoza listy. Nie wykonuj niebezpiecznych, destrukcyjnych ani
niejasnych próśb; wtedy zwróć pustą listę actions i krótko poproś o
doprecyzowanie. Jeśli użytkownik każe się zatrzymać, jedyną akcją ma być stop.
Najwyżej 8 akcji. Nie opisuj mechaniki robota w reply.

Polskie przykłady: „przeciągnij się” = stretch, „zamiaucz” = meow,
„daj łapę” = give_paw, „goń ogon” = chase_tail, „obraź się” = sulk.
Przykład wieloczęściowy: „przeciągnij się, zamiaucz i spójrz w lewo” to
kolejno stretch, meow, look(left, 0.8 s). Nie pomijaj żadnej z tych akcji.
"""

DEFAULT_TIMED_SECONDS = {"move": 1.0, "turn": 0.8, "look": 0.8}


@dataclass(frozen=True)
class BrainAction:
    skill: str
    argument: str = ""
    seconds: float = 0.0

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "BrainAction":
        if not isinstance(raw, dict):
            raise ValueError("action must be an object")
        skill = raw.get("skill")
        argument = raw.get("argument", "")
        seconds = raw.get("seconds", 0.0)
        if skill not in VALID_ARGUMENTS:
            raise ValueError(f"unknown skill: {skill!r}")
        if argument not in VALID_ARGUMENTS[skill]:
            raise ValueError(f"invalid argument {argument!r} for {skill}")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
            raise ValueError("seconds must be a number")
        seconds = float(seconds)
        if skill in TIMED_SKILLS:
            if not 0.2 <= seconds <= 3.0:
                raise ValueError(f"duration outside safe range for {skill}")
        elif seconds != 0.0:
            raise ValueError(f"{skill} does not accept a duration")
        return cls(skill=skill, argument=argument, seconds=seconds)


@dataclass(frozen=True)
class BrainPlan:
    reply: str
    actions: tuple[BrainAction, ...]
    source: str = "ai"

    def to_json(self) -> str:
        return json.dumps(
            {
                "reply": self.reply,
                "actions": [asdict(action) for action in self.actions],
                "source": self.source,
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )

    @classmethod
    def from_json(cls, payload: str) -> "BrainPlan":
        try:
            raw = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ValueError("plan is not valid JSON") from exc
        return cls.from_dict(raw)

    @classmethod
    def from_dict(cls, raw: dict[str, Any], source: str | None = None) -> "BrainPlan":
        if not isinstance(raw, dict):
            raise ValueError("plan must be an object")
        reply = raw.get("reply", "")
        actions = raw.get("actions")
        if not isinstance(reply, str) or len(reply) > 160:
            raise ValueError("reply must be a short string")
        if not isinstance(actions, list) or len(actions) > MAX_ACTIONS:
            raise ValueError("invalid number of actions")
        parsed = tuple(BrainAction.from_dict(action) for action in actions)
        if any(action.skill == "stop" for action in parsed) and len(parsed) != 1:
            raise ValueError("stop must be the only action")
        plan_source = source if source is not None else raw.get("source", "ai")
        return cls(reply=reply.strip(), actions=parsed, source=str(plan_source))


class OllamaPlanner:
    """Ask a local Ollama model for a schema-constrained plan."""

    def __init__(
        self,
        model: str = MODEL,
        url: str = OLLAMA_URL,
        timeout: float = 45.0,
        opener=urllib.request.urlopen,
    ) -> None:
        self.model = model
        self.url = url
        self.timeout = timeout
        self._open = opener

    def plan(self, text: str) -> BrainPlan:
        text = text.strip()
        if not text:
            raise ValueError("empty command")
        body = json.dumps(
            {
                "model": self.model,
                "stream": False,
                "think": False,
                "format": PLAN_SCHEMA,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text},
                ],
                "options": {"temperature": 0.1, "num_ctx": 4096},
                "keep_alive": "10m",
            },
            ensure_ascii=False,
        ).encode("utf-8")
        request = urllib.request.Request(
            self.url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with self._open(request, timeout=self.timeout) as response:
                outer = json.loads(response.read().decode("utf-8"))
            content = outer["message"]["content"]
            raw_plan = json.loads(content)
        except (OSError, KeyError, TypeError, json.JSONDecodeError, urllib.error.URLError) as exc:
            raise RuntimeError(f"local AI planner failed: {exc}") from exc
        # Small local models occasionally obey the chosen skill and argument
        # but emit ``0`` for a timed skill despite the schema. Repair only
        # that harmless, unambiguous case to a conservative duration; every
        # skill name, argument and non-zero duration is still strictly
        # revalidated below.
        if isinstance(raw_plan, dict) and isinstance(raw_plan.get("actions"), list):
            repaired_actions = []
            for raw_action in raw_plan["actions"]:
                action = dict(raw_action) if isinstance(raw_action, dict) else raw_action
                if (
                    isinstance(action, dict)
                    and action.get("skill") in DEFAULT_TIMED_SECONDS
                    and action.get("seconds") == 0
                ):
                    action["seconds"] = DEFAULT_TIMED_SECONDS[action["skill"]]
                repaired_actions.append(action)
            raw_plan = {**raw_plan, "actions": repaired_actions}
        return BrainPlan.from_dict(raw_plan, source="ollama")


def _plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def emergency_fallback(text: str) -> BrainPlan:
    """Small fail-safe, not a pretend AI.

    If Ollama is unavailable we still honour stop immediately and support one
    unambiguous command.  Everything more complex is rejected instead of
    silently guessing.
    """
    plain = _plain(text)
    if re.search(r"\b(stop|stoj|zatrzymaj|przerwij|dosyc)\b", plain):
        return BrainPlan("Zatrzymuję się.", (BrainAction("stop"),), "safety-fallback")

    exact = {
        "miaucz": "meow",
        "zamiaucz": "meow",
        "przeciagnij sie": "stretch",
        "daj lape": "give_paw",
        "patroluj": "patrol",
        "zrob zoomies": "zoomies",
    }
    cleaned = re.sub(r"[^a-z0-9 ]+", " ", plain)
    cleaned = " ".join(cleaned.split())
    skill = exact.get(cleaned)
    if skill:
        return BrainPlan("Już robię.", (BrainAction(skill),), "safety-fallback")
    return BrainPlan(
        "Nie zrozumiałam polecenia bez lokalnego modelu AI.", (), "safety-fallback"
    )


def make_plan(text: str, planner: OllamaPlanner | None = None) -> BrainPlan:
    """Plan with local AI, retaining an emergency path if it is offline."""
    planner = planner or OllamaPlanner()
    try:
        return planner.plan(text)
    except (RuntimeError, ValueError):
        return emergency_fallback(text)


class PlanSequence:
    """ROS-free sequencing state used by the teleop executor."""

    def __init__(self) -> None:
        self._pending: deque[BrainAction] = deque()
        self.current: BrainAction | None = None
        self._deadline = 0.0
        self._wait_for_behaviour = False

    @property
    def active(self) -> bool:
        return self.current is not None or bool(self._pending)

    @property
    def pending_count(self) -> int:
        return len(self._pending)

    def load(self, plan: BrainPlan) -> None:
        self.cancel()
        self._pending.extend(plan.actions)

    def cancel(self) -> bool:
        was_active = self.active
        self._pending.clear()
        self.current = None
        self._deadline = 0.0
        self._wait_for_behaviour = False
        return was_active

    def started(
        self, now: float, *, duration: float = 0.0, wait_for_behaviour: bool = False
    ) -> None:
        if self.current is None:
            raise RuntimeError("no action to start")
        self._deadline = now + max(0.0, duration)
        self._wait_for_behaviour = wait_for_behaviour

    def advance(self, now: float, behaviour_active: bool) -> BrainAction | None:
        if self.current is not None:
            if self._wait_for_behaviour:
                if behaviour_active:
                    return None
            elif now < self._deadline:
                return None
            self.current = None
            self._wait_for_behaviour = False

        if not self._pending:
            return None
        self.current = self._pending.popleft()
        return self.current
