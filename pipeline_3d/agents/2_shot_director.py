#!/usr/bin/env python3
"""Stage 2 — Shot Director.

Turns an approved visual plan into camera and staging *intent*, never into
engine transforms. The resulting contract is shared by Unity and Blender.
"""
import argparse
import json
from pathlib import Path

from openrouter_client import call_openrouter


SHOT_DIRECTOR_SYSTEM_PROMPT = """You are a Shot Director for an educational cinematic video.

You receive a Visual Plan that already answers what the audience should see.
Your job is only to decide how that visual idea should be staged and observed:
composition, semantic camera movement, focus, pacing, emphasis, performance,
and transitions.

Do not redesign the visual concept merely to add motion. A static or slow
atmospheric shot can be the best direction. Do not enforce any fixed time-based
visual-change rule.

Never output coordinates, rotations, FOV, focal length, camera distances,
keyframes, screen ratios, lens values, simulation settings, physics values,
or renderer-specific instructions. The renderer owns all numerical decisions.

Allowed camera.shot: establishing, wide, medium, close_up, macro, overhead,
cross_section, diagram.
Allowed camera.movement: static, slow_descend, pull_back, push_in, orbit,
track, rise, reveal, drift.
Allowed camera.pace: still, slow, measured, energetic.
Allowed camera.emphasis: scale, vulnerability, discovery, danger, process,
comparison, emotion, information.
Allowed composition: centered_iconic, rule_of_thirds, vertical_reveal,
layered_depth, silhouette, side_profile, top_down, split_comparison.
Allowed action values: idle, pick_up, throw, descend, float, bob, fall, impact, arrive, swim, orbit, rotate,
approach, retreat, reveal, transform, pulse, interact.
Allowed timing values: opening, middle, closing, continuous.
Allowed graphics.type: distance_marker, scale_label, data_label, timer,
location_pin, arrow, callout, comparison_overlay, process_overlay,
radial_overlay, none.

Return valid JSON only."""


def validate_and_repair_critical_actions(result: dict, action_graph: dict | None) -> dict:
    """Make the Action Graph a hard semantic contract, even if a model omits a verb.

    This is intentionally not a renderer repair: it only restores the explicit
    semantic action and its event id to an already overlapping directed shot.
    """
    if not action_graph:
        return result
    shots = result.get("shots", [])
    for event in action_graph.get("events", []):
        if event.get("importance") != "critical":
            continue
        event_id = event["event_id"]
        start, end = float(event["timeline"]["start"]), float(event["timeline"]["end"])
        covered = [shot for shot in shots if event_id in shot.get("covered_event_ids", [])
                   and float(shot["timeline"]["start"]) < end and float(shot["timeline"]["end"]) > start]
        if not covered:
            covered = [shot for shot in shots if float(shot["timeline"]["start"]) < end
                       and float(shot["timeline"]["end"]) > start]
            if not covered:
                raise ValueError(f"Shot Director omitted critical event {event_id} ({event.get('action') or event.get('event_type')}).")
            covered[0].setdefault("covered_event_ids", []).append(event_id)
        physical_actions = {"pick_up", "throw", "fall", "impact", "arrive"}
        if event.get("action") not in physical_actions:
            continue
        if any(item.get("action") == event["action"] for shot in covered for item in shot.get("animation", [])):
            continue
        subject = event.get("subject") or event.get("object") or "subject"
        covered[0].setdefault("animation", []).append({
            "actor": f"character_{subject}", "action": event["action"],
            "timing": "continuous", "intensity": "moderate", "event_id": event_id,
        })
    return result


def direct_shots(visual_plan_file: Path, action_graph_file: Path | None = None) -> dict:
    visual_plan = json.loads(visual_plan_file.read_text(encoding="utf-8"))
    beats = visual_plan.get("beats", [])
    if not beats:
        raise ValueError("Visual plan has no beats.")

    prompt = f"""Direct these semantic visual beats:
{json.dumps(visual_plan, ensure_ascii=False, indent=2)}

Return this JSON shape:
{{
  "shot_direction_version": "1.0",
  "shots": [
    {{
      "shot_id": "SHOT_001",
      "beat_id": "BEAT_001",
      "covered_event_ids": ["EVT_001"],
      "timeline": {{"start": 0.0, "end": 4.0}},
      "visual": {{
        "concept": "copied or concisely refined visual concept",
        "environment": "deep_ocean",
        "subjects": [{{"asset": "submarine", "role": "primary", "purpose": "scale reference"}}]
      }},
      "camera": {{
        "shot": "wide",
        "composition": "vertical_reveal",
        "movement": "slow_descend",
        "focus": "submarine",
        "pace": "slow",
        "emphasis": "scale"
      }},
      "animation": [
        {{"actor": "submarine", "action": "descend", "timing": "continuous", "intensity": "subtle"}}
      ],
      "graphics": [
        {{"type": "distance_marker", "content": "11 km", "purpose": "label the depth", "timing": "closing"}}
      ],
      "transition": "cut"
    }}
  ]
}}

Rules:
- Preserve every beat's timeline coverage. You may make multiple shots from one
  beat only when the visual idea genuinely needs distinct views; their ranges
  must be contiguous and exactly cover that beat.
- Copy every relevant event id from the beat into `covered_event_ids`. A critical
  event must be visibly staged: use the matching semantic animation action when
  applicable (e.g. throw, fall, impact), rather than replacing it with scenery.
- `shot_id` must be globally unique and use e.g. SHOT_001 or SHOT_001_B.
- Keep concepts, environments, and subjects grounded in the Visual Plan.
- `graphics` may be empty; `animation` may be empty when stillness is deliberate.
- Use `transition` one of cut, dissolve, match_cut, or continuous.
- Do not introduce technical fields."""

    print(f"🎬 [Shot Director] Directing {len(beats)} semantic visual beat(s)...")
    result = call_openrouter(
        prompt=prompt,
        system_prompt=SHOT_DIRECTOR_SYSTEM_PROMPT,
        model="google/gemini-3.6-flash",
        temperature=0.3,
    )
    action_graph = json.loads(action_graph_file.read_text(encoding="utf-8")) if action_graph_file else None
    return validate_and_repair_critical_actions(result, action_graph)


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2: semantic Shot Director")
    parser.add_argument("--visual-plan", required=True)
    parser.add_argument("--action-graph", default=None)
    parser.add_argument("--output", default="shot_directions.json")
    args = parser.parse_args()
    result = direct_shots(Path(args.visual_plan), Path(args.action_graph) if args.action_graph else None)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ [Shot Director] Saved: {args.output}")


if __name__ == "__main__":
    main()
