"""The AI is untrusted; plans crossing into ROS must be small and validated."""

import io
import json

import pytest

from robot_cat_teleop.brain import (
    PLAN_SCHEMA,
    BrainAction,
    BrainPlan,
    OllamaPlanner,
    PlanSequence,
    emergency_fallback,
)


def action(skill, argument="", seconds=0.0):
    return {"skill": skill, "argument": argument, "seconds": seconds}


def test_valid_plan_round_trips_as_utf8_json():
    plan = BrainPlan(
        "Już idę.",
        (BrainAction("look", "left", 0.8), BrainAction("meow")),
    )
    assert BrainPlan.from_json(plan.to_json()) == plan


@pytest.mark.parametrize(
    "bad",
    [
        action("fly"),
        action("move", "up", 1.0),
        action("move", "forward", 9.0),
        action("meow", "", 1.0),
        action("tail", "sideways", 0.0),
    ],
)
def test_untrusted_or_out_of_range_actions_are_rejected(bad):
    with pytest.raises(ValueError):
        BrainAction.from_dict(bad)


def test_stop_cannot_be_hidden_inside_a_longer_plan():
    with pytest.raises(ValueError, match="stop must be the only"):
        BrainPlan.from_dict(
            {"reply": "", "actions": [action("meow"), action("stop")]}
        )


def test_plan_has_a_hard_action_limit():
    with pytest.raises(ValueError, match="number"):
        BrainPlan.from_dict({"reply": "", "actions": [action("meow")] * 9})


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def test_ollama_is_given_the_schema_and_its_answer_is_revalidated():
    captured = {}

    def open_request(request, timeout):
        captured.update(json.loads(request.data))
        inner = json.dumps(
            {"reply": "Robię obchód.", "actions": [action("patrol")]},
            ensure_ascii=False,
        )
        return FakeResponse(json.dumps({"message": {"content": inner}}).encode())

    plan = OllamaPlanner(opener=open_request).plan("sprawdź mieszkanie")
    assert plan.actions == (BrainAction("patrol"),)
    assert plan.source == "ollama"
    assert captured["format"] == PLAN_SCHEMA
    assert captured["stream"] is False
    assert captured["think"] is False


def test_ollama_repairs_only_zero_duration_for_a_known_timed_skill():
    def open_request(request, timeout):
        inner = json.dumps(
            {"reply": "Patrzę.", "actions": [action("look", "left", 0.0)]}
        )
        return FakeResponse(json.dumps({"message": {"content": inner}}).encode())

    plan = OllamaPlanner(opener=open_request).plan("spójrz w lewo")
    assert plan.actions == (BrainAction("look", "left", 0.8),)


def test_emergency_stop_survives_ai_outage_and_polish_diacritics():
    plan = emergency_fallback("Kocie, zatrzymaj się natychmiast!")
    assert plan.actions == (BrainAction("stop"),)
    assert plan.source == "safety-fallback"


def test_fallback_does_not_guess_a_complex_intention():
    assert emergency_fallback("zrób coś ciekawego").actions == ()


def test_sequence_waits_for_duration_before_advancing():
    sequence = PlanSequence()
    sequence.load(
        BrainPlan("", (BrainAction("look", "left", 1.0), BrainAction("meow")))
    )
    first = sequence.advance(10.0, behaviour_active=False)
    assert first.skill == "look"
    sequence.started(10.0, duration=1.0)
    assert sequence.advance(10.9, behaviour_active=False) is None
    assert sequence.advance(11.0, behaviour_active=False).skill == "meow"


def test_sequence_waits_for_behaviour_completion_not_a_guessed_timeout():
    sequence = PlanSequence()
    sequence.load(
        BrainPlan("", (BrainAction("patrol"), BrainAction("meow")))
    )
    assert sequence.advance(0.0, False).skill == "patrol"
    sequence.started(0.0, wait_for_behaviour=True)
    assert sequence.advance(100.0, True) is None
    assert sequence.advance(100.1, False).skill == "meow"


def test_loading_a_new_plan_atomically_replaces_the_old_one():
    sequence = PlanSequence()
    sequence.load(BrainPlan("", (BrainAction("patrol"), BrainAction("meow"))))
    sequence.advance(0.0, False)
    sequence.load(BrainPlan("", (BrainAction("stop"),)))
    assert sequence.advance(0.1, False).skill == "stop"
    assert sequence.pending_count == 0
