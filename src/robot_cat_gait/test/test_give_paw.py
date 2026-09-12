import pytest

from robot_cat_gait.gait import GaitGenerator


def test_zero_amount_is_exactly_neutral_stance():
    gait = GaitGenerator()
    assert gait.give_paw_pose(0.0) == pytest.approx(gait.stand())


def test_front_left_paw_lifts_more_than_weight_shifting_support_leg():
    gait = GaitGenerator()
    stand = gait.stand()
    paw = gait.give_paw_pose(1.0)
    assert len(paw) == 12
    assert paw[0:3] != pytest.approx(stand[0:3])
    front_left_motion = max(abs(a - b) for a, b in zip(paw[0:3], stand[0:3]))
    rear_left_motion = max(abs(a - b) for a, b in zip(paw[6:9], stand[6:9]))
    assert front_left_motion > 2.0 * rear_left_motion


def test_amount_is_clamped_to_safe_range():
    gait = GaitGenerator()
    assert gait.give_paw_pose(-2.0) == pytest.approx(gait.give_paw_pose(0.0))
    assert gait.give_paw_pose(3.0) == pytest.approx(gait.give_paw_pose(1.0))
