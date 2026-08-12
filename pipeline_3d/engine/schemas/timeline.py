"""Strict timeline schema for deterministic scene construction."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from engine.shot_grammar.actions import ACTIONS
from engine.shot_grammar.cameras import CAMERA_MOVEMENTS, CAMERA_PRESETS
from engine.shot_grammar.effects import EFFECTS, ENVIRONMENTS


class TimelineValidationError(ValueError):
    """Raised when a timeline violates the production contract."""


@dataclass(frozen=True)
class CameraSpec:
    preset: str
    target: str | None = None
    movement: str | None = None
    distance: float | None = None
    height: float | None = None
    lens: float | None = None


@dataclass(frozen=True)
class SubjectSpec:
    id: str
    asset_id: str
    role: str = "prop"
    action: str = "IDLE"


@dataclass(frozen=True)
class ShotSpec:
    id: str
    start: float
    end: float
    environment: str
    camera: CameraSpec
    subjects: tuple[SubjectSpec, ...] = field(default_factory=tuple)
    effects: tuple[str, ...] = field(default_factory=tuple)
    narration: str = ""

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass(frozen=True)
class TimelineSpec:
    project: str
    fps: int
    resolution: tuple[int, int]
    audio: str | None
    subtitles: str | None
    shots: tuple[ShotSpec, ...]


def _fail(path: str, message: str) -> None:
    raise TimelineValidationError(f"{path}: {message}")


def _as_str(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        _fail(path, "must be a non-empty string")
    return value


def _as_number(value: Any, path: str) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        _fail(path, "must be a number")
    return float(value)


def _choice(value: Any, allowed: frozenset[str], path: str) -> str:
    choice = _as_str(value, path).upper()
    if choice not in allowed:
        _fail(path, f"unsupported value {choice!r}; expected one of {sorted(allowed)}")
    return choice


def _parse_camera(raw: Any, path: str) -> CameraSpec:
    if not isinstance(raw, dict):
        _fail(path, "must be an object")
    return CameraSpec(
        preset=_choice(raw.get("preset"), CAMERA_PRESETS, f"{path}.preset"),
        target=raw.get("target"),
        movement=_choice(raw["movement"], CAMERA_MOVEMENTS, f"{path}.movement") if "movement" in raw else None,
        distance=_as_number(raw["distance"], f"{path}.distance") if "distance" in raw else None,
        height=_as_number(raw["height"], f"{path}.height") if "height" in raw else None,
        lens=_as_number(raw["lens"], f"{path}.lens") if "lens" in raw else None,
    )


def _parse_subject(raw: Any, path: str) -> SubjectSpec:
    if not isinstance(raw, dict):
        _fail(path, "must be an object")
    return SubjectSpec(
        id=_as_str(raw.get("id"), f"{path}.id"),
        asset_id=_as_str(raw.get("asset_id"), f"{path}.asset_id"),
        role=_as_str(raw.get("role", "prop"), f"{path}.role"),
        action=_choice(raw.get("action", "IDLE"), ACTIONS, f"{path}.action"),
    )


def load_timeline(path: Path) -> TimelineSpec:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise TimelineValidationError(f"cannot read {path}: {error}") from error
    except json.JSONDecodeError as error:
        raise TimelineValidationError(f"invalid JSON in {path}: {error}") from error

    if not isinstance(raw, dict):
        _fail("timeline", "must be an object")
    resolution = raw.get("resolution")
    if not isinstance(resolution, list) or len(resolution) != 2:
        _fail("resolution", "must be [width, height]")
    width, height = resolution
    if not all(isinstance(value, int) and value > 0 for value in (width, height)):
        _fail("resolution", "values must be positive integers")
    fps = raw.get("fps")
    if not isinstance(fps, int) or fps <= 0:
        _fail("fps", "must be a positive integer")
    shots_raw = raw.get("shots")
    if not isinstance(shots_raw, list) or not shots_raw:
        _fail("shots", "must be a non-empty array")

    shots: list[ShotSpec] = []
    previous_end = -1.0
    ids: set[str] = set()
    for index, shot_raw in enumerate(shots_raw):
        path_prefix = f"shots[{index}]"
        if not isinstance(shot_raw, dict):
            _fail(path_prefix, "must be an object")
        shot_id = _as_str(shot_raw.get("id"), f"{path_prefix}.id")
        if shot_id in ids:
            _fail(f"{path_prefix}.id", "must be unique")
        ids.add(shot_id)
        start = _as_number(shot_raw.get("start"), f"{path_prefix}.start")
        end = _as_number(shot_raw.get("end"), f"{path_prefix}.end")
        if end <= start:
            _fail(path_prefix, "end must be greater than start")
        if start < previous_end:
            _fail(path_prefix, "shots must be ordered without overlap")
        previous_end = end
        subjects_raw = shot_raw.get("subjects", [])
        effects_raw = shot_raw.get("effects", [])
        if not isinstance(subjects_raw, list) or not isinstance(effects_raw, list):
            _fail(path_prefix, "subjects and effects must be arrays")
        shots.append(ShotSpec(
            id=shot_id,
            start=start,
            end=end,
            environment=_choice(shot_raw.get("environment"), ENVIRONMENTS, f"{path_prefix}.environment"),
            camera=_parse_camera(shot_raw.get("camera"), f"{path_prefix}.camera"),
            subjects=tuple(_parse_subject(value, f"{path_prefix}.subjects[{i}]") for i, value in enumerate(subjects_raw)),
            effects=tuple(_choice(value, EFFECTS, f"{path_prefix}.effects[{i}]") for i, value in enumerate(effects_raw)),
            narration=shot_raw.get("narration", ""),
        ))
    return TimelineSpec(
        project=_as_str(raw.get("project"), "project"),
        fps=fps,
        resolution=(width, height),
        audio=raw.get("audio"),
        subtitles=raw.get("subtitles"),
        shots=tuple(shots),
    )
