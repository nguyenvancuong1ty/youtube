#!/usr/bin/env python3
"""
Action-grounded 3D Production Pipeline Runner.
Transcript -> Action Graph -> Visual Planner -> Shot Director -> Scene DSL -> Unity.
"""
import sys
import os
import json
import subprocess
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
AGENTS_DIR = BASE_DIR / "agents"


def run_command_live(cmd: list[str], cwd: Path = BASE_DIR, env: dict | None = None):
    """Run a subprocess and stream output live."""
    print(f"\n▶️ Running: {' '.join(cmd)}")
    proc = subprocess.Popen(cmd, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in proc.stdout:
        print(line, end="")
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {proc.returncode}")


def main():
    parser = argparse.ArgumentParser(description="Action-grounded Unity 3D Pipeline Runner")
    parser.add_argument(
        "--project-dir",
        type=str,
        default="../restart-market-research/production/ocean_friend_vi",
        help="Path to project directory"
    )
    parser.add_argument("--renderer", choices=["unity", "blender"], default="unity")
    parser.add_argument("--offline-actions", action="store_true", help="Use deterministic extractor fallback; timestamps are estimated.")
    parser.add_argument(
        "--shots",
        type=int,
        nargs="+",
        default=[0, 1, 2],
        help="Shot indices to process (e.g. 0 1 2 for 3-shot MVP)"
    )
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    aligned_timeline = project_dir / "timeline_transcript_vi_words.json"
    timeline_file = aligned_timeline if aligned_timeline.exists() else project_dir / "timeline_transcript_vi.json"
    audio_file = project_dir / "narration_vi_v2_cot_with_music_15pct.mp3"
    srt_file = project_dir / "captions_vi.srt"

    if not timeline_file.exists():
        raise FileNotFoundError(f"Missing timeline file: {timeline_file}")
    if not audio_file.exists():
        raise FileNotFoundError(f"Missing audio file: {audio_file}")
    if not srt_file.exists():
        raise FileNotFoundError(f"Missing subtitle file: {srt_file}")

    scenes_dir = project_dir / "scenes_action"
    clips_dir = project_dir / "clips"
    action_graph_file = project_dir / "action_graph.json"
    visual_plan_file = project_dir / "visual_plan.json"
    directions_file = project_dir / "shot_directions.json"
    final_output = project_dir / "final_mvp_video.mp4"

    # Clean old clips
    if clips_dir.exists():
        for f in clips_dir.glob("*.mp4"):
            f.unlink()

    print("================================================================================")
    print("🎬 STARTING MASTER MULTI-AGENT 3D PRODUCTION PIPELINE")
    print(f"👉 Project: {project_dir.name}")
    print(f"👉 Target Shots: {args.shots}")
    print("================================================================================\n")

    # STEP 1: Action extraction
    print("--------------------------------------------------------------------------------")
    print("🧩 STEP 1 / 5: ACTION EXTRACTOR - Transcript ground truth")
    print("--------------------------------------------------------------------------------")
    action_cmd = [
        "python3",
        str(AGENTS_DIR / "0_action_extractor.py"),
        "--timeline", str(timeline_file),
        "--shots", *[str(s) for s in args.shots],
        "--output", str(action_graph_file),
    ]
    if args.offline_actions: action_cmd.append("--offline")
    run_command_live(action_cmd)

    # STEP 2: Visual Planner
    print("\n--------------------------------------------------------------------------------")
    print("🎨 STEP 2 / 5: VISUAL PLANNER - Action-preserving visual beats")
    print("--------------------------------------------------------------------------------")
    run_command_live([
        "python3", str(AGENTS_DIR / "1_visual_planner.py"), "--timeline", str(timeline_file),
        "--action-graph", str(action_graph_file), "--shots", *[str(s) for s in args.shots], "--output", str(visual_plan_file)
    ])

    # STEP 3: Shot Director and compiler gate
    run_command_live([
        "python3", str(AGENTS_DIR / "2_shot_director.py"), "--visual-plan", str(visual_plan_file),
        "--action-graph", str(action_graph_file), "--output", str(directions_file)
    ])
    run_command_live(["python3", str(AGENTS_DIR / "3_scene_dsl_compiler.py"), "--visual-plan", str(visual_plan_file), "--directions", str(directions_file), "--action-graph", str(action_graph_file), "--output-dir", str(scenes_dir)])

    # STEP 4: Renderer queue
    print("\n--------------------------------------------------------------------------------")
    print(f"🚀 STEP 4 / 5: {args.renderer.upper()} RENDERER - Rendering action-grounded scenes")
    print("--------------------------------------------------------------------------------")
    render_env = os.environ.copy(); render_env["RENDERER"] = args.renderer
    run_command_live([
        "node",
        str(AGENTS_DIR / "3_queue_orchestrator.js"),
        str(scenes_dir),
        str(clips_dir)
    ], env=render_env)

    # STEP 5: FFmpeg Assembly
    print("\n--------------------------------------------------------------------------------")
    print("🎞️ STEP 5 / 5: FFMPEG ASSEMBLY - Muxing Final Master Video")
    print("--------------------------------------------------------------------------------")
    run_command_live([
        "python3",
        str(AGENTS_DIR / "5_assembly_agent.py"),
        "--clips-dir", str(clips_dir),
        "--audio", str(audio_file),
        "--captions", str(srt_file),
        "--output", str(final_output)
    ])

    print("\n================================================================================")
    print("🎉 MULTI-AGENT 3D PRODUCTION PIPELINE COMPLETED SUCCESSFULLY!")
    print(f"👉 Final Video Output: {final_output}")
    print("================================================================================\n")


if __name__ == "__main__":
    main()
