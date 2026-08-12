"""Blender CLI integration for deterministic per-shot rendering."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from engine.schemas.timeline import ShotSpec, TimelineSpec

ROOT = Path(__file__).resolve().parents[2]
SCENE_BUILDER = ROOT / "workers" / "blender" / "scene_builder.py"


def shot_payload(timeline: TimelineSpec, shot: ShotSpec, scene_path: Path, output_path: Path, preview: bool = False) -> dict:
    return {
        "project": timeline.project,
        "fps": timeline.fps,
        "resolution": list(timeline.resolution),
        "shot": {
            "id": shot.id,
            "start": shot.start,
            "end": shot.end,
            "environment": shot.environment,
            "camera": {
                "preset": shot.camera.preset,
                "target": shot.camera.target,
                "movement": shot.camera.movement,
                "distance": shot.camera.distance,
                "height": shot.camera.height,
                "lens": shot.camera.lens,
            },
            "subjects": [subject.__dict__ for subject in shot.subjects],
            "effects": list(shot.effects),
            "narration": shot.narration,
        },
        "scene_path": str(scene_path.resolve()),
        "output_path": str(output_path.resolve()),
        "asset_manifest_dir": str((ROOT / "assets" / "manifests").resolve()),
        "preview": preview,
    }


def render_shot(blender: str, timeline: TimelineSpec, shot: ShotSpec, scene_dir: Path, output_dir: Path, preview: bool = False) -> Path:
    scene_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    scene_path = scene_dir / f"{shot.id}.blend"
    output_path = output_dir / f"{shot.id}{'.png' if preview else '.mp4'}"
    payload_path = scene_dir / f"{shot.id}.render.json"
    payload_path.write_text(json.dumps(shot_payload(timeline, shot, scene_path, output_path, preview), ensure_ascii=False, indent=2), encoding="utf-8")
    command = [blender, "--background", "--python", str(SCENE_BUILDER), "--", "--request", str(payload_path)]
    print(f"Rendering {shot.id}: {' '.join(command)}")
    subprocess.run(command, check=True)
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError(f"Blender finished without creating {output_path}")
    return output_path


def main() -> int:
    """Worker entry point invoked by orchestration only; not directly by users."""
    print("Use python -m apps.orchestrator.main render instead.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
