import pytest

from robot_cat_teleop.behaviors import (
    BehaviourArbiter,
    F002,
    F005,
    F006,
    F007,
    F011,
    F018,
    F028,
)
from robot_cat_teleop.autonomy import RobotPose


def test_suspicious_wall_stares_then_meows_and_leaves():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    assert cat.trigger(F007, 10.0)
    stare = cat.step(15.0, 0.05)
    assert stare is not None
    assert stare.vx == 0.0
    assert stare.head_pan > 0.4

    question = cat.step(22.01, 0.05)
    assert question is not None and question.meow
    assert not cat.step(22.06, 0.05).meow
    assert cat.step(23.2, 0.05).vx > 0.0


def test_give_paw_lifts_holds_and_lowers():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    cat.trigger(F018, 0.0)
    assert cat.step(0.5, 0.05).paw == 0.0
    assert 0.0 < cat.step(1.15, 0.05).paw < 1.0
    assert cat.step(2.0, 0.05).paw == pytest.approx(1.0)
    assert 0.0 < cat.step(3.4, 0.05).paw < 1.0


def test_chasing_tail_turns_and_tracks_tail_with_head():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    cat.trigger(F006, 0.0)
    a = cat.step(0.6, 0.05)
    b = cat.step(1.2, 0.05)
    assert a.wz > 0.0
    assert a.head_pan != pytest.approx(b.head_pan)
    assert a.tail != pytest.approx(b.tail)


def test_sulk_looks_away_turns_then_walks_away():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    cat.trigger(F002, 0.0)
    assert cat.step(0.4, 0.05).head_tilt < 0.0
    assert cat.step(1.5, 0.05).wz < 0.0
    assert cat.step(2.5, 0.05).vx == pytest.approx(0.30)


def test_manual_cancel_stops_output_immediately():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    cat.trigger(F007, 1.0)
    assert cat.cancel(2.0)
    assert cat.step(2.0, 0.05) is None


def test_higher_priority_behaviour_cannot_be_preempted_by_low_priority():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    cat.trigger(F018, 0.0)
    assert not cat.trigger(F006, 0.5)
    assert cat.active == F018


def test_spreadsheet_cooldown_is_enforced_when_enabled():
    cat = BehaviourArbiter(cooldown_scale=1.0)
    cat.trigger(F002, 0.0)
    cat.cancel(2.0)
    assert not cat.trigger(F002, 21.9)
    assert cat.trigger(F002, 22.0)


def test_autonomous_behaviour_requires_a_tracked_pose():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    assert not cat.trigger(F005, 0.0)
    assert cat.active is None


def test_zoomies_are_routed_through_the_same_behaviour_arbiter():
    cat = BehaviourArbiter(cooldown_scale=0.0)
    pose = RobotPose(-1.45, -3.55, 0.0)
    assert cat.trigger(F005, 0.0, pose=pose)
    command = cat.step(0.1, 0.05, pose=pose)
    assert command is not None
    assert command.vx != 0.0 or command.wz != 0.0


@pytest.mark.parametrize("behaviour", [F002, F005, F006, F007, F011, F018, F028])
def test_every_behaviour_finishes_and_releases_control(behaviour):
    cat = BehaviourArbiter(cooldown_scale=0.0)
    pose = RobotPose(0.0, 0.0, 0.0)
    cat.trigger(behaviour, 0.0, pose=pose)
    assert cat.step(1000.0, 0.05, pose=pose) is None
    assert cat.active is None
