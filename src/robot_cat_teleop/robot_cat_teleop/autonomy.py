"""Map-aware autonomous routes for the apartment simulation.

Gazebo camera and lidar sensors are not usable in the native macOS build, but
the simulator still publishes the model pose on ``dynamic_pose/info``.  This
module deliberately consumes only that pose and a small, explicit occupancy
map matching ``apartment_world.sdf``.  The route planner and controller are
pure Python, so they can be tested without ROS or Gazebo and later fed by real
odometry / IMU data on the physical cat.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass


F005 = "F005"
F011 = "F011"
F028 = "F028"
AUTONOMOUS_BEHAVIOURS = frozenset((F005, F011, F028))


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def wrap_angle(angle: float) -> float:
    """Wrap radians to [-pi, pi]."""
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


@dataclass(frozen=True)
class RobotPose:
    x: float
    y: float
    yaw: float
    z: float = 0.17
    roll: float = 0.0
    pitch: float = 0.0

    @classmethod
    def from_quaternion(
        cls,
        position: tuple[float, float, float],
        quaternion: tuple[float, float, float, float],
    ) -> "RobotPose":
        """Create a 2.5-D pose from Gazebo's (x, y, z, w) quaternion."""
        qx, qy, qz, qw = quaternion
        sinr_cosp = 2.0 * (qw * qx + qy * qz)
        cosr_cosp = 1.0 - 2.0 * (qx * qx + qy * qy)
        roll = math.atan2(sinr_cosp, cosr_cosp)

        sinp = 2.0 * (qw * qy - qz * qx)
        pitch = math.copysign(math.pi / 2.0, sinp) if abs(sinp) >= 1.0 else math.asin(sinp)

        siny_cosp = 2.0 * (qw * qz + qx * qy)
        cosy_cosp = 1.0 - 2.0 * (qy * qy + qz * qz)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        return cls(position[0], position[1], yaw, position[2], roll, pitch)

    @property
    def upright(self) -> bool:
        # Generous enough for normal gait roll, strict enough to stop before a
        # fallen cat keeps scraping itself across the floor.
        return self.z >= 0.09 and abs(self.roll) < 0.65 and abs(self.pitch) < 0.65


@dataclass(frozen=True)
class Rectangle:
    min_x: float
    max_x: float
    min_y: float
    max_y: float

    def contains(self, x: float, y: float, margin: float = 0.0) -> bool:
        return (
            self.min_x - margin <= x <= self.max_x + margin
            and self.min_y - margin <= y <= self.max_y + margin
        )


# Conservative furniture guards copied from apartment_world.sdf. They include
# kickboards and chair legs down to floor level, matching the physical world:
# autonomous routes must never plan through a gap manual driving cannot use.
APARTMENT_OBSTACLES = (
    Rectangle(-0.425, 0.955, -3.840, -0.480),  # kitchen island
    Rectangle(-3.707, -2.807, -2.455, 0.325),  # west counter
    Rectangle(0.386, 1.786, 1.379, 2.639),
    Rectangle(-3.596, -2.356, 5.846, 7.096),
    Rectangle(-1.260, 0.210, 4.643, 5.633),
    Rectangle(-3.852, -2.822, -3.369, -2.349),
    Rectangle(-0.651, 0.489, 1.415, 2.125),
    Rectangle(-2.595, -0.345, -5.044, -4.764),  # south cabinets
    Rectangle(0.939, 1.539, -3.481, -2.881),  # kitchen chairs
    Rectangle(0.969, 1.569, -2.676, -2.076),
    Rectangle(0.929, 1.529, -1.910, -1.310),
    # Kitchen / living-room structures reconstructed from horizontal slices
    # of the rendered mesh.  There is no doorway at x=-2.1: the safe route
    # passes around their eastern ends (x > roughly 2.0 with clearance).
    Rectangle(-3.649, -0.605, 1.257, 1.431),  # low kitchen divider
    Rectangle(-2.743, -2.643, 0.289, 1.197),  # west passage jamb
    Rectangle(-3.649, 1.766, 2.275, 3.028),  # central room block
    Rectangle(-3.067, -2.409, 6.515, 7.075),
    Rectangle(-3.590, -2.932, 5.898, 6.458),
    Rectangle(1.640, 2.360, -3.775, -2.225),  # sofa
)


class ApartmentMap:
    """Inflated occupancy grid and deterministic A* route planner."""

    def __init__(
        self,
        *,
        resolution: float = 0.18,
        clearance: float = 0.22,
        min_x: float = -3.55,
        max_x: float = 3.50,
        min_y: float = -7.05,
        max_y: float = 7.05,
        obstacles: tuple[Rectangle, ...] = APARTMENT_OBSTACLES,
    ) -> None:
        self.resolution = resolution
        self.clearance = clearance
        self.min_x, self.max_x = min_x, max_x
        self.min_y, self.max_y = min_y, max_y
        self.obstacles = obstacles
        self._nx = int(math.floor((max_x - min_x) / resolution)) + 1
        self._ny = int(math.floor((max_y - min_y) / resolution)) + 1

    def is_free(self, point: tuple[float, float]) -> bool:
        x, y = point
        if not (self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y):
            return False
        return not any(o.contains(x, y, self.clearance) for o in self.obstacles)

    def line_is_free(
        self, start: tuple[float, float], end: tuple[float, float]
    ) -> bool:
        distance = math.dist(start, end)
        samples = max(1, int(math.ceil(distance / (self.resolution * 0.45))))
        for i in range(samples + 1):
            amount = i / samples
            point = (
                start[0] + (end[0] - start[0]) * amount,
                start[1] + (end[1] - start[1]) * amount,
            )
            if not self.is_free(point):
                return False
        return True

    def _world(self, cell: tuple[int, int]) -> tuple[float, float]:
        return (
            self.min_x + cell[0] * self.resolution,
            self.min_y + cell[1] * self.resolution,
        )

    def _valid_cell(self, cell: tuple[int, int]) -> bool:
        x, y = cell
        return 0 <= x < self._nx and 0 <= y < self._ny and self.is_free(self._world(cell))

    def _nearest_free_cell(self, point: tuple[float, float]) -> tuple[int, int]:
        rough = (
            int(round((point[0] - self.min_x) / self.resolution)),
            int(round((point[1] - self.min_y) / self.resolution)),
        )
        rough = (
            int(clamp(rough[0], 0, self._nx - 1)),
            int(clamp(rough[1], 0, self._ny - 1)),
        )
        if self._valid_cell(rough):
            return rough

        best: tuple[float, tuple[int, int]] | None = None
        for x in range(self._nx):
            for y in range(self._ny):
                cell = (x, y)
                if not self._valid_cell(cell):
                    continue
                distance = math.dist(point, self._world(cell))
                if best is None or distance < best[0]:
                    best = (distance, cell)
        if best is None:
            raise RuntimeError("apartment map contains no free cell")
        return best[1]

    def _neighbours(self, cell: tuple[int, int]):
        x, y = cell
        for dx, dy in (
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (1, 1),
            (1, -1),
            (-1, 1),
            (-1, -1),
        ):
            neighbour = (x + dx, y + dy)
            if not self._valid_cell(neighbour):
                continue
            # Do not squeeze diagonally between two inflated corners.
            if dx and dy:
                if not self._valid_cell((x + dx, y)) or not self._valid_cell((x, y + dy)):
                    continue
            yield neighbour, math.sqrt(2.0) if dx and dy else 1.0

    def plan(
        self, start: tuple[float, float], goal: tuple[float, float]
    ) -> list[tuple[float, float]]:
        """Return smoothed world-space targets, excluding ``start``."""
        start_cell = self._nearest_free_cell(start)
        goal_cell = self._nearest_free_cell(goal)

        queue: list[tuple[float, int, tuple[int, int]]] = []
        serial = 0
        heapq.heappush(queue, (0.0, serial, start_cell))
        came_from: dict[tuple[int, int], tuple[int, int] | None] = {start_cell: None}
        cost = {start_cell: 0.0}

        while queue:
            _, _, current = heapq.heappop(queue)
            if current == goal_cell:
                break
            for neighbour, step_cost in self._neighbours(current):
                new_cost = cost[current] + step_cost
                if neighbour in cost and new_cost >= cost[neighbour]:
                    continue
                cost[neighbour] = new_cost
                came_from[neighbour] = current
                serial += 1
                heuristic = math.dist(neighbour, goal_cell)
                heapq.heappush(queue, (new_cost + heuristic, serial, neighbour))

        if goal_cell not in came_from:
            raise RuntimeError(f"no apartment route from {start!r} to {goal!r}")

        cells = []
        cursor: tuple[int, int] | None = goal_cell
        while cursor is not None:
            cells.append(cursor)
            cursor = came_from[cursor]
        cells.reverse()

        start_free = self._world(start_cell)
        goal_free = self._world(goal_cell)
        raw = [start_free] + [self._world(cell) for cell in cells[1:]]
        if self.is_free(goal) and self.line_is_free(raw[-1], goal):
            raw.append(goal)
        elif raw[-1] != goal_free:
            raw.append(goal_free)

        # Greedily skip grid points while retaining collision-free line of
        # sight.  The cat then makes a handful of natural arcs rather than
        # stopping at every 18 cm grid cell.
        smoothed: list[tuple[float, float]] = []
        index = 0
        while index < len(raw) - 1:
            candidate = len(raw) - 1
            while candidate > index + 1 and not self.line_is_free(raw[index], raw[candidate]):
                candidate -= 1
            smoothed.append(raw[candidate])
            index = candidate

        if not self.is_free(start):
            smoothed.insert(0, start_free)
        return smoothed


@dataclass(frozen=True)
class RouteStop:
    x: float
    y: float
    dwell: float = 0.0
    meow: bool = False


@dataclass(frozen=True)
class AutonomyCommand:
    vx: float = 0.0
    wz: float = 0.0
    head_pan: float = 0.0
    head_tilt: float = 0.0
    tail: float = 0.7
    meow: bool = False
    done: bool = False
    failed: bool = False


_KITCHEN = (-1.45, -3.55)
_KITCHEN_NEAR = (2.25, 0.45)
_PASSAGE = (2.35, 1.92)
_LIVING_NEAR = (2.30, 3.35)
_LIVING = (1.55, 3.65)

_PATROL_POINTS = (
    _KITCHEN,
    (1.25, -1.05),
    _KITCHEN_NEAR,
    _PASSAGE,
    _LIVING_NEAR,
    _LIVING,
    (2.25, 6.00),
    (0.85, 6.35),
)


class AutonomousRoute:
    """Closed-loop waypoint follower for F005, F011 and F028."""

    _TIMEOUT = {F005: 35.0, F011: 70.0, F028: 300.0}
    # Zoomies deliberately use almost the full stable gait envelope. Patrol
    # and the theatrical room visit stay slower and more deliberate.
    _SPEED = {F005: 0.50, F011: 0.27, F028: 0.24}

    def __init__(
        self,
        behaviour: str,
        pose: RobotPose,
        now: float,
        apartment_map: ApartmentMap | None = None,
    ) -> None:
        if behaviour not in AUTONOMOUS_BEHAVIOURS:
            raise ValueError(f"not an autonomous behaviour: {behaviour}")
        self.behaviour = behaviour
        self.started_at = now
        self.map = apartment_map or ApartmentMap()
        self._stops = self._make_stops(behaviour, pose)
        self._stop_index = 0
        self._path: list[tuple[float, float]] = []
        self._pause_until: float | None = None
        self._emit_meow = False
        self._best_distance = math.inf
        self._last_progress = now

    @staticmethod
    def _make_stops(behaviour: str, pose: RobotPose) -> list[RouteStop]:
        if behaviour == F005:
            # Choose the other room, not a hard-coded direction. Triggering
            # zoomies again therefore sends the cat back the other way.
            target = _LIVING if pose.y < 1.45 else _KITCHEN
            return [RouteStop(*target, dwell=0.35)]

        if behaviour == F011:
            # Step over the room boundary, announce the visit exactly once,
            # then return to where the important meeting began.
            target = _LIVING_NEAR if pose.y < 1.45 else _KITCHEN_NEAR
            return [
                RouteStop(*target, dwell=0.85, meow=True),
                RouteStop(pose.x, pose.y, dwell=0.0),
            ]

        nearest = min(
            range(len(_PATROL_POINTS)),
            key=lambda i: math.dist((pose.x, pose.y), _PATROL_POINTS[i]),
        )
        ordered = list(_PATROL_POINTS[nearest:] + _PATROL_POINTS[:nearest])
        # One full lap and a return to the exact starting place.
        return [RouteStop(*point, dwell=0.35) for point in ordered] + [
            RouteStop(pose.x, pose.y)
        ]

    @property
    def stops(self) -> tuple[RouteStop, ...]:
        return tuple(self._stops)

    @property
    def path(self) -> tuple[tuple[float, float], ...]:
        return tuple(self._path)

    def _plan_current_leg(self, pose: RobotPose, now: float) -> bool:
        if self._stop_index >= len(self._stops):
            return False
        stop = self._stops[self._stop_index]
        self._path = self.map.plan((pose.x, pose.y), (stop.x, stop.y))
        self._best_distance = math.inf
        self._last_progress = now
        return True

    def _arrive(self, now: float) -> AutonomyCommand:
        stop = self._stops[self._stop_index]
        self._pause_until = now + stop.dwell
        self._emit_meow = stop.meow
        return self._stationary(now)

    def _stationary(self, now: float) -> AutonomyCommand:
        meow, self._emit_meow = self._emit_meow, False
        if self._pause_until is not None and now < self._pause_until:
            return self._decorate(0.0, 0.0, now, meow=meow)

        self._pause_until = None
        self._stop_index += 1
        self._path.clear()
        if self._stop_index >= len(self._stops):
            return AutonomyCommand(meow=meow, done=True)
        return self._decorate(0.0, 0.0, now, meow=meow)

    def _decorate(
        self, vx: float, wz: float, now: float, *, meow: bool = False
    ) -> AutonomyCommand:
        elapsed = now - self.started_at
        if self.behaviour == F005:
            # Ears would be back on real hardware; the available head and tail
            # still sell the gleeful sprint without destabilising the trunk.
            return AutonomyCommand(vx, wz, 0.06 * math.sin(elapsed * 6.0), -0.03, 0.88, meow)
        if self.behaviour == F028:
            return AutonomyCommand(vx, wz, 0.30 * math.sin(elapsed * 1.25), 0.06, 0.58, meow)
        return AutonomyCommand(vx, wz, 0.08, 0.12, 0.76, meow)

    def step(self, pose: RobotPose | None, now: float, dt: float) -> AutonomyCommand:
        del dt  # kept in the interface for future acceleration limiting
        if now - self.started_at >= self._TIMEOUT[self.behaviour]:
            return AutonomyCommand(done=True, failed=True)
        if pose is None:
            return self._decorate(0.0, 0.0, now)
        if not pose.upright:
            return AutonomyCommand(done=True, failed=True)
        if self._pause_until is not None:
            return self._stationary(now)
        if self._stop_index >= len(self._stops):
            return AutonomyCommand(done=True)
        if not self._path and not self._plan_current_leg(pose, now):
            return AutonomyCommand(done=True)

        # Consume any target already reached.  Smoothed paths normally have
        # only 2-5 targets, so this cannot become a costly loop.
        while self._path:
            target = self._path[0]
            distance = math.dist((pose.x, pose.y), target)
            if distance >= 0.17:
                break
            self._path.pop(0)
            self._best_distance = math.inf
            self._last_progress = now
        if not self._path:
            return self._arrive(now)

        target = self._path[0]
        distance = math.dist((pose.x, pose.y), target)
        if distance < self._best_distance - 0.035:
            self._best_distance = distance
            self._last_progress = now
        if now - self._last_progress > 6.0:
            # A wheel robot could keep grinding into an obstruction. A cat
            # should stop, preserve its dignity and give control back.
            return AutonomyCommand(done=True, failed=True)

        desired = math.atan2(target[1] - pose.y, target[0] - pose.x)
        error = wrap_angle(desired - pose.yaw)
        wz = clamp(1.7 * error, -1.0, 1.0)
        if abs(error) > 0.78:
            vx = 0.0
        else:
            speed = self._SPEED[self.behaviour]
            approach = clamp(distance / 0.60, 0.38, 1.0)
            steering = max(0.28, math.cos(error))
            vx = speed * approach * steering
        return self._decorate(vx, wz, now)
