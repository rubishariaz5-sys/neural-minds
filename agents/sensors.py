
def get_sensor_target(observation, detection_distance=5.0):
    """Estimate a hidden object's position using sensor readings."""

    readings = observation.sensor_readings

    if not readings:
        return None

    # Select the strongest sensor signal.
    strongest_reading = max(
        readings,
        key=lambda reading: reading.signal_strength
    )

    x, y, z = observation.own_position
    dx, dy, dz = observation.world_dimensions

    direction = strongest_reading.estimated_direction

    # Estimate the hidden object's position.
    target = (
        x + direction[0] * detection_distance,
        y + direction[1] * detection_distance,
        z + direction[2] * detection_distance,
    )

    # Keep the estimated position inside world boundaries.
    target = tuple(
        max(0.0, min(value, limit))
        for value, limit in zip(target, (dx, dy, dz))
    )

    return target


def detect_obstacles(observation):
    """Return obstacles detected by the agent's observation."""

    return observation.nearby_obstacles


def is_position_blocked(position, obstacles):
    """Check whether a position is inside a reported obstacle."""

    for obstacle in obstacles:
        center = obstacle["center"]
        size = obstacle["size"]

        if all(
            abs(position[i] - center[i]) <= size[i] / 2
            for i in range(3)
        ):
            return True

    return False
