"""Rig worker contract for a TokenRig/SkinTokens runtime installed elsewhere."""

from __future__ import annotations

from pathlib import Path

from workers.external import invoke


def rig(command: str, source_glb: Path, output_glb: Path) -> None:
    invoke(command, {"input_mesh": str(source_glb), "format": "glb", "rig": "humanoid_v1"}, output_glb)
