"""Asset worker contract for a Hunyuan3D runtime installed elsewhere."""

from __future__ import annotations

from pathlib import Path

from workers.external import invoke


def generate(command: str, asset_id: str, prompt: str, output_glb: Path) -> None:
    invoke(command, {"asset_id": asset_id, "prompt": prompt, "format": "glb"}, output_glb)
