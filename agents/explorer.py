
from agents.pathfinding import astar_path
from agents.sensors import get_sensor_target, detect_obstacles, is_position_blocked


def choose_position(observation, step_size=2.5):
    """Choose the next movement using A* pathfinding."""

    x, y, z = observation.own_position
    dx, dy, dz = observation.world_dimensions

    # Assign different exploration areas to the agents.
    margin = step_size * 2

    targets = {
        "1": (dx - margin, y, dz - margin),
        "2": (dx - margin, y, margin),
        "3": (margin, y, dz - margin),
    }

    agent_number = observation.agent_id.split("-")[-1]
    goal = targets.get(agent_number, (dx / 2, y, dz / 2))

    # Move towards a sensor-detected target if available.
    sensor_target = get_sensor_target(observation)

    if sensor_target is not None:
        goal = sensor_target

    obstacles = detect_obstacles(observation)

    # Find a path using A*.
    path = astar_path(
        start=observation.own_position,
        goal=goal,
        world_dimensions=observation.world_dimensions,
        obstacles=obstacles,
        step_size=step_size,
    )

    if path:
        return path[0]

    # Fallback movement if no path is available.
    candidates = [
        (x + step_size, y, z),
        (x - step_size, y, z),
        (x, y, z + step_size),
        (x, y, z - step_size),
    ]

    for point in candidates:
        if any(
            value < 0 or value > limit
            for value, limit in zip(point, (dx, dy, dz))
        ):
            continue

        if not is_position_blocked(point, obstacles):
            return point

    return observation.own_position
