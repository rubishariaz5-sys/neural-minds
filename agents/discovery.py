class DiscoveryTracker:
    """Track possible hidden objects detected by sensors."""

    def __init__(self):
        self.discoveries = []

    def record_detection(self, observation):
        readings = observation.sensor_readings

        if not readings:
            return None

        strongest = max(
            readings,
            key=lambda reading: reading.signal_strength
        )

        x, y, z = observation.own_position
        direction = strongest.estimated_direction

        estimated_position = (
            x + direction[0] * 5.0,
            y + direction[1] * 5.0,
            z + direction[2] * 5.0,
        )

        detection = {
            "agent_id": observation.agent_id,
            "position": estimated_position,
            "confidence": strongest.confidence,
            "signal_strength": strongest.signal_strength,
        }

        self.discoveries.append(detection)
        return detection