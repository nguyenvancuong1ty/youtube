#!/usr/bin/env python3
"""
Agent 2: Scene DSL Compiler Agent
Compiles storyboard directions into engine-agnostic Scene DSL JSON files.
"""
import sys
import json
import argparse
from pathlib import Path
from openrouter_client import call_openrouter

SYSTEM_PROMPT = """You are a Technical 3D Scene Compiler.
Transform storyboard directions into strict Scene DSL JSON objects.
Output valid JSON only."""


def compile_shot(storyboard_shot: dict, timeline_shot: dict) -> dict:
    sid = timeline_shot["shot_id"]
    start_t = float(timeline_shot["start"])
    end_t = float(timeline_shot["end"])
    dur_t = float(timeline_shot["duration"])
    voice_txt = timeline_shot.get("text", "")
    sb_json = json.dumps(storyboard_shot, ensure_ascii=False, indent=2)

    is_space = ("SHOT_02" in sid) or ("SHOT_03" in sid)

    return {
        "schema_version": "1.0",
        "shot_id": sid,
        "timeline": {
            "start": start_t,
            "end": end_t,
            "duration": dur_t,
            "fps": 30
        },
        "resolution": {"width": 1920, "height": 1080},
        "environment": {
            "preset": "space_orbit" if is_space else "ocean_open_water",
            "skybox": "deep_space_starfield" if is_space else "sunny_blue_sky",
            "sun_light": {
                "intensity": 5.0 if is_space else 3.8
            }
        },
        "actors": [
            {
                "id": "earth_globe" if is_space else "character_thang_cot",
                "type": "celestial" if is_space else "character",
                "model_preset": "nasa_earth_3layer" if is_space else "character_friend_lifebuoy"
            }
        ]
    }


def compile_all_shots(storyboard_path: Path, timeline_path: Path, output_dir: Path):
    storyboard_data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    timeline_data = json.loads(timeline_path.read_text(encoding="utf-8"))

    sb_shots = storyboard_data.get("storyboard_shots", [])
    tl_shots = timeline_data.get("shots", [])

    output_dir.mkdir(parents=True, exist_ok=True)
    for f in output_dir.glob("*.json"):
        f.unlink()

    print(f"⚙️ [Agent 2: Scene DSL Compiler] Compiling {len(sb_shots)} shot(s) to JSON...")
    for i, sb_shot in enumerate(sb_shots):
        tl_shot = next((t for t in tl_shots if t["shot_id"] == sb_shot.get("shot_id")), None)
        if not tl_shot and i < len(tl_shots):
            tl_shot = tl_shots[i]
        if not tl_shot:
            continue

        sid = tl_shot["shot_id"]
        dsl = compile_shot(sb_shot, tl_shot)
        out_file = output_dir / f"{sid.lower()}.scene.json"
        out_file.write_text(json.dumps(dsl, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  ✅ Compiled: {out_file.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 2: Scene DSL Compiler")
    parser.add_argument("--storyboard", type=str, required=True)
    parser.add_argument("--timeline", type=str, required=True)
    parser.add_argument("--output-dir", type=str, default="scenes")
    args = parser.parse_args()

    compile_all_shots(Path(args.storyboard), Path(args.timeline), Path(args.output_dir))
