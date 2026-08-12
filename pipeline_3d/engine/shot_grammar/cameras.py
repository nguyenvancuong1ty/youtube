"""Production camera grammar and deterministic Phase 1 realizations."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CameraPreset:
    """Default local camera transform around the selected subject."""

    location: tuple[float, float, float]
    lens: float
    movement: str = "STATIC"
    dutch_roll: float = 0.0


# Every public preset has a Phase 1 Blender implementation. Timeline authors may
# still override lens, distance, height, or movement in the shot camera object.
CAMERA_PRESET_SPECS: dict[str, CameraPreset] = {
    # Shot sizes
    "EXTREME_WIDE": CameraPreset((0.0, -24.0, 11.0), 24),
    "ESTABLISHING_WIDE": CameraPreset((0.0, -14.0, 6.0), 35),
    "FULL_SHOT": CameraPreset((0.0, -8.0, 3.0), 45),
    "COWBOY": CameraPreset((0.0, -5.0, 2.3), 55),
    "MEDIUM": CameraPreset((0.0, -4.0, 2.1), 55),
    "CLOSEUP": CameraPreset((0.0, -2.3, 1.75), 70),
    "EXTREME_CLOSEUP": CameraPreset((0.0, -1.15, 1.68), 100),
    # Angles
    "LOW_ANGLE": CameraPreset((0.0, -5.5, 0.35), 42),
    "HIGH_ANGLE": CameraPreset((0.0, -6.5, 7.0), 45),
    "TOP_DOWN": CameraPreset((0.0, -0.05, 14.0), 50),
    "BIRD_EYE": CameraPreset((8.0, -8.0, 18.0), 32),
    "WORM_EYE": CameraPreset((0.0, -3.4, 0.08), 28),
    "DUTCH_ANGLE": CameraPreset((2.2, -5.0, 2.4), 50, dutch_roll=18.0),
    # Point of view and subject relation
    "FIRST_PERSON": CameraPreset((0.0, -0.25, 1.68), 38),
    "POINT_OF_VIEW": CameraPreset((0.0, -0.7, 1.65), 45),
    "OVER_SHOULDER": CameraPreset((-1.35, -3.8, 2.05), 50),
    "TRACKING": CameraPreset((-5.0, -7.0, 2.6), 42, movement="FOLLOW"),
    "OBJECT_FOLLOW": CameraPreset((0.0, -5.5, 2.4), 55, movement="FOLLOW"),
    # Dynamic moves
    "DOLLY_IN": CameraPreset((0.0, -11.0, 2.8), 50, movement="DOLLY_IN"),
    "DOLLY_OUT": CameraPreset((0.0, -3.3, 2.3), 50, movement="DOLLY_OUT"),
    "DOLLY_ZOOM": CameraPreset((0.0, -9.0, 2.6), 35, movement="DOLLY_ZOOM"),
    "ORBIT": CameraPreset((7.0, -7.0, 3.5), 50, movement="ORBIT"),
    "PAN_LEFT": CameraPreset((0.0, -7.0, 2.8), 45, movement="PAN_LEFT"),
    "PAN_RIGHT": CameraPreset((0.0, -7.0, 2.8), 45, movement="PAN_RIGHT"),
    "TILT_UP": CameraPreset((0.0, -6.0, 1.5), 45, movement="TILT_UP"),
    "TILT_DOWN": CameraPreset((0.0, -6.0, 4.5), 45, movement="TILT_DOWN"),
}

CAMERA_PRESETS = frozenset(CAMERA_PRESET_SPECS)
CAMERA_MOVEMENTS = frozenset({
    "STATIC", "FOLLOW", "DOLLY_IN", "DOLLY_OUT", "DOLLY_ZOOM", "ORBIT",
    "PAN_LEFT", "PAN_RIGHT", "TILT_UP", "TILT_DOWN",
})
