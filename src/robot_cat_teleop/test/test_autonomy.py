import math

import pytest

from robot_cat_teleop.autonomy import (
    F005,
    F011,
    F028,
    ApartmentMap,
    AutonomousRoute,
    RobotPose,
    wrap_angle,
)


def pose(x, y, yaw=0.0, **kwargs):
    return RobotPose(x, y, yaw, **kwargs)


def test_angle_wrap_takes_shortest_turn_across_pi():
    assert wrap_angle(math.pi + 0.2) == pytest.approx(-math.pi + 0.2)
    assert wrap_angle(-math.pi - 0.2) == pytest.approx(math.pi - 0.2)


def test_quaternion_is_converted_to_planar_pose_and_tilt():
    yaw = 0.8
    cat = RobotPose.from_quaternion(
        (1.0, -2.0, 0.17),
        (0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)),
    )
    assert cat.x == 1.0
    assert cat.y == -2.0
    assert cat.yaw == pytest.approx(yaw)
    assert cat.upright


def test_fallen_pose_is_not_considered_safe_to_drive():
    assert not pose(0.0, 0.0, z=0.05).upright
    assert not pose(0.0, 0.0, roll=0.8).upright
    assert not pose(0.0, 0.0, pitch=-0.8).upright


def test_map_plans_around_walls_between_kitchen_and_living_room():
    apartment = ApartmentMap()
    start = (-1.45, -3.55)
    goal = (1.55, 3.65)
    path = apartment.plan(start, goal)
    assert path
    assert path[-1] == pytest.approx(goal)

    previous = start
    for target in path:
        assert apartment.is_free(target)
        assert apartment.line_is_free(previous, target)
        previous = target

    # The rendered divider is continuous on the west side.  Both it and the
    # central wall must be passed at their open eastern ends.
    crossing_x = []
    points = [start] + path
    for a, b in zip(points, points[1:]):
        if min(a[1], b[1]) <= 1.34 <= max(a[1], b[1]) and a[1] != b[1]:
            amount = (1.34 - a[1]) / (b[1] - a[1])
            crossing_x.append(a[0] + amount * (b[0] - a[0]))
    assert crossing_x
    assert all(x > 1.95 for x in crossing_x)


def test_kitchen_wall_rejects_the_old_fake_west_doorway():
    apartment = ApartmentMap()
    assert not apartment.is_free((-2.1, 1.34))

    path = apartment.plan((0.0, 0.0), (1.55, 3.65))
    points = [(0.0, 0.0)] + path
    crossing_x = []
    for a, b in zip(points, points[1:]):
        if min(a[1], b[1]) <= 1.34 <= max(a[1], b[1]) and a[1] != b[1]:
            amount = (1.34 - a[1]) / (b[1] - a[1])
            crossing_x.append(a[0] + amount * (b[0] - a[0]))
    assert crossing_x
    assert all(x > 1.95 for x in crossing_x)

    central_crossing_x = []
    for a, b in zip(points, points[1:]):
        if min(a[1], b[1]) <= 2.65 <= max(a[1], b[1]) and a[1] != b[1]:
            amount = (2.65 - a[1]) / (b[1] - a[1])
            central_crossing_x.append(a[0] + amount * (b[0] - a[0]))
    assert central_crossing_x
    assert all(x > 1.95 for x in central_crossing_x)


def test_zoomies_use_the_fast_stable_gait_speed():
    assert AutonomousRoute._SPEED[F005] == pytest.approx(0.50)


def test_zoomies_select_the_opposite_room():
    from_kitchen = AutonomousRoute(F005, pose(-1.4, -3.5), 0.0)
    from_living = AutonomousRoute(F005, pose(1.5, 3.6), 0.0)
    assert from_kitchen.stops[0].y > 2.0
    assert from_living.stops[0].y < 0.0


def test_zoomies_turn_in_place_before_running_the_wrong_way():
    route = AutonomousRoute(F005, pose(-1.4, -3.5, yaw=-math.pi / 2), 0.0)
    command = route.step(pose(-1.4, -3.5, yaw=-math.pi / 2), 0.1, 0.05)
    assert command.vx == 0.0
    assert command.wz != 0.0


def test_zoomies_abort_as_soon_as_cat_tips_over():
    route = AutonomousRoute(F005, pose(-1.4, -3.5), 0.0)
    command = route.step(pose(-1.4, -3.5, roll=0.9), 0.1, 0.05)
    assert command.done
    assert command.failed
    assert command.vx == 0.0
    assert command.wz == 0.0


def test_patrol_covers_both_rooms_and_returns_to_start():
    start = pose(0.0, 0.0)
    route = AutonomousRoute(F028, start, 0.0)
    assert min(stop.y for stop in route.stops) < -3.0
    assert max(stop.y for stop in route.stops) > 6.0
    assert route.stops[-1].x == pytest.approx(start.x)
    assert route.stops[-1].y == pytest.approx(start.y)


def test_room_visit_meows_once_then_sets_a_return_stop():
    start = pose(-1.5, 0.4)
    route = AutonomousRoute(F011, start, 0.0)
    room = route.stops[0]

    arrival = route.step(pose(room.x, room.y), 0.1, 0.05)
    waiting = route.step(pose(room.x, room.y), 0.2, 0.05)
    assert arrival.meow
    assert not waiting.meow
    assert route.stops[-1].x == pytest.approx(start.x)
    assert route.stops[-1].y == pytest.approx(start.y)


def test_missing_pose_holds_still_until_tracking_recovers():
    route = AutonomousRoute(F028, pose(0.0, 0.0), 0.0)
    command = route.step(None, 0.1, 0.05)
    assert not command.done
    assert command.vx == 0.0
    assert command.wz == 0.0


@pytest.mark.parametrize(
    "behaviour,limit",
    [(F005, 40.0), (F011, 75.0), (F028, 310.0)],
)
def test_complete_routes_in_closed_loop_kinematic_simulation(behaviour, limit):
    """Exercise planning, turning, driving, arrivals and dwell as one loop."""
    dt = 0.05
    now = 0.0
    cat = pose(0.0, 0.0)
    route = AutonomousRoute(behaviour, cat, now)
    meows = 0

    while now < limit:
        now += dt
        command = route.step(cat, now, dt)
        meows += int(command.meow)
        if command.done:
            assert not command.failed
            break
        yaw = wrap_angle(cat.yaw + command.wz * dt)
        cat = pose(
            cat.x + command.vx * math.cos(yaw) * dt,
            cat.y + command.vx * math.sin(yaw) * dt,
            yaw,
        )
    else:
        pytest.fail(f"{behaviour} did not finish in {limit} simulated seconds")

    assert meows == (1 if behaviour == F011 else 0)
