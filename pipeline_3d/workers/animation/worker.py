"""Animation worker contract; library selection and retargeting remain deterministic."""

from __future__ import annotations

from pathlib import Path

from workers.external import invoke


def retarget(command: str, character_glb: Path, animation_file: Path, output_glb: Path, speed: float = 1.0) -> None:
    invoke(command, {"character": str(character_glb), "animation": str(animation_file), "speed": speed, "format": "glb"}, output_glb)
