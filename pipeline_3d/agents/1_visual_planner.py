#!/usr/bin/env python3
"""Stage 1 — Visual Planner.

Answers only: *what should the viewer see?*  It deliberately has no camera,
coordinate, FOV, physics, or renderer vocabulary.
"""
import argparse
import json
from pathlib import Path

from openrouter_client import call_openrouter


VISUAL_PLANNER_SYSTEM_PROMPT = """You are a Visual Planner for an educational cinematic video.

Your job is to decide what the audience needs to SEE in order to understand,
feel, or remember the narration. Think in visual concepts, scale comparisons,
spatial relationships, processes, diagrams, and atmosphere.

You are NOT a cinematographer or a renderer. Never output camera instructions,
coordinates, rotations, FOV, lens values, keyframes, screen percentages,
physics settings, wave settings, lighting values, or engine-specific details.

Narration sentences and visual beats are deliberately independent. You may:
- use one visual beat for several adjacent sentences when one continuous idea is
  clearer;
- split a dense sentence into multiple visual beats when the meaning needs it;
- keep an atmospheric visual still when that is the clearest choice.

Use visual variety only when it serves the meaning. Do not impose a beat every
few seconds and do not reuse stock actions such as falling, splashing, HUDs, or
pull-backs unless the narration itself calls for them.

Allowed visual_type values: establishing, subject_close_up, scale_comparison,
spatial_reveal, process_visualization, cross_section, diagram,
character_action, environmental, data_visualization, macro, atmospheric.
Allowed environment values: ocean_surface, underwater_abyss, deep_ocean,
space, land, interior, abstract_diagram, neutral_studio.

Return valid JSON only."""


def selected_timeline_shots(timeline: dict, indices: list[int] | None) -> list[dict]:
    shots = timeline.get("shots", [])
    if indices is None:
        return shots
    return [shots[index] for index in indices if 0 <= index < len(shots)]


def plan_visuals(timeline_file: Path, action_graph_file: Path, shot_indices: list[int] | None = None) -> dict:
    timeline = json.loads(timeline_file.read_text(encoding="utf-8"))
    action_graph = json.loads(action_graph_file.read_text(encoding="utf-8"))
    shots = selected_timeline_shots(timeline, shot_indices)
    if not shots:
        raise ValueError("No timeline shots selected for visual planning.")

    prompt = f"""Create a semantic visual plan for this selected timeline.

Timeline shots:
{json.dumps(shots, ensure_ascii=False, indent=2)}

Action Graph (this is visual ground truth):
{json.dumps(action_graph, ensure_ascii=False, indent=2)}

Return this JSON shape:
{{
  "visual_plan_version": "1.0",
  "beats": [
    {{
      "beat_id": "BEAT_001",
      "source_shot_ids": ["SHOT_001"],
      "event_ids": ["EVT_001"],
      "timeline": {{"start": 0.0, "end": 4.0}},
      "narration_summary": "short paraphrase of the relevant narration",
      "viewer_takeaway": "what the viewer should understand or feel",
      "visual_concept": "the central visual idea",
      "visual_type": "scale_comparison",
      "environment": "deep_ocean",
      "subjects": [
        {{"asset": "submarine", "role": "primary", "purpose": "human scale reference"}}
      ],
      "visual_strategy": "how this concept communicates the takeaway",
      "graphics": [
        {{"type": "distance_marker", "content": "11 km", "purpose": "label the depth"}}
      ],
      "continuity_note": "optional relationship to the adjacent beat"
    }}
  ]
}}

Rules:
- Every selected moment must be covered once, in chronological order. Adjacent
  selected narration may share a beat; a beat may be split later by Shot Director.
- Every `critical` Action Graph event must appear in exactly one beat's
  `event_ids`, whose timeline overlaps that event. Do not replace an action with
  a generic environmental image: its visual strategy must state how it is shown.
- A beat must contain only one `critical` action event when those actions happen
  at different times (for example: throw → fall → impact). Make one contiguous,
  time-aligned beat per action using that event's exact start and end times.
- `narrative_setup` is a required story beat: show its relationship/tone without
  inventing a specific place. `distance_to_land` is a required fact beat whose
  timeline must exactly cover the narrated number and include that number.
- `source_shot_ids` must use only the supplied shot ids.
- Subject assets are semantic names such as character_friend_lifebuoy,
  submarine, whale_blue, earth_globe, iss_station, trex_skull, ocean_floor.
- Graphics are optional explanatory devices, not mandatory decoration.
- Do not add technical production fields."""

    print(f"🧠 [Visual Planner] Planning meaning-first visuals for {len(shots)} timeline segment(s)...")
    return call_openrouter(
        prompt=prompt,
        system_prompt=VISUAL_PLANNER_SYSTEM_PROMPT,
        model="google/gemini-3.6-flash",
        temperature=0.35,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 1: semantic Visual Planner")
    parser.add_argument("--timeline", required=True)
    parser.add_argument("--action-graph", required=True)
    parser.add_argument("--shots", type=int, nargs="+", default=None, help="0-based timeline indexes; omit for all")
    parser.add_argument("--output", default="visual_plan.json")
    args = parser.parse_args()
    result = plan_visuals(Path(args.timeline), Path(args.action_graph), args.shots)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ [Visual Planner] Saved: {args.output}")


if __name__ == "__main__":
    main()
