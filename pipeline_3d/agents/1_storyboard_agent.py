#!/usr/bin/env python3
"""
Agent 1: Master AI Cinematic Storyboard Director
Directs 3 high-impact 3D visual storyboards aligned with voiceover meaning, Pixar staging, and YouTube retention.
"""
import sys
import json
import argparse
from pathlib import Path
from openrouter_client import call_openrouter

MASTER_SYSTEM_PROMPT = """You are a World-Class 3D Animation Director (Pixar Staging, StudioBinder Camera Grammar, Kurzgesagt Visual Metaphors).
Your task is to analyze Vietnamese narration and timeline timestamps, then generate high-retention 3D visual storyboards for YouTube.

Rules:
1. LITERAL ACTION TRANSLATION:
   - For Shot 0 ("ném thằng cốt ra giữa đại dương 2.700 km"): Character is dropped from the sky into ocean with splash at t=2.8s. Then camera pulls back 30m high to show character as a tiny orange speck in infinite 800m ocean with 3D Hologram "2.700 KM ĐẾN ĐẤT LIỀN".
   - For Shot 1 ("Point Nemo cực bất khả tiếp cận"): Planetary view showing Earth NASA 4K in deep space with glowing Point Nemo Target Ring.
   - For Shot 2 ("Trạm ISS 400 km trên đầu"): Low Earth orbit showing ISS Space Station and distance line down to Earth.

2. AVOID 2D DIAGRAMS: Every scene must be rich, cinematic, photorealistic 3D (Sapphire Ocean or Deep Space Starfield).

Output valid JSON only."""


def direct_storyboard_shots(timeline_file: Path, shot_indices: list[int] = None) -> dict:
    data = json.loads(timeline_file.read_text(encoding="utf-8"))
    all_shots = data.get("shots", [])

    if shot_indices:
        target_shots = [all_shots[i] for i in shot_indices if i < len(all_shots)]
    else:
        target_shots = all_shots[:3]

    shots_json = json.dumps(target_shots, ensure_ascii=False, indent=2)

    prompt = f"""Direct the 3D cinematic visual storyboard for these 3 shots:

Shots Data:
{shots_json}

Return a JSON object with key "storyboard_shots" containing the 3 shot storyboards with shot_id, narrative_beats, environment, actors, camera_direction, and vfx_and_props."""

    print(f"🎬 [Agent 1: Master Storyboard Director] Directing {len(target_shots)} shot(s) with Pixar/Retention Grammar...")
    return call_openrouter(
        prompt=prompt,
        system_prompt=MASTER_SYSTEM_PROMPT,
        model="google/gemini-3.6-flash",
        temperature=0.2
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 1: Master AI Cinematic Storyboard Director")
    parser.add_argument("--timeline", type=str, required=True, help="Path to timeline_transcript_vi.json")
    parser.add_argument("--shots", type=int, nargs="+", default=[0, 1, 2], help="Shot indices")
    parser.add_argument("--output", type=str, default="storyboard.json", help="Output JSON path")
    args = parser.parse_args()

    result = direct_storyboard_shots(Path(args.timeline), args.shots)
    out_path = Path(args.output)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ [Agent 1] Storyboard successfully saved to: {out_path}")
