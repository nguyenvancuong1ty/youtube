#!/usr/bin/env python3
"""Stage 3 — deterministic semantic Scene DSL compiler.

This compiler does not ask a model to invent technical parameters. It preserves
the Shot Director's intent and validates the portable v2 contract. Each renderer
is responsible for resolving that intent into transforms, lens settings, timing
curves, collision handling, and simulation parameters.
"""
import argparse
import json
from pathlib import Path

try:
    import jsonschema
except ImportError:  # A useful error is clearer than silently shipping invalid scenes.
    jsonschema = None


BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = BASE_DIR / "schemas" / "scene_dsl.schema.json"


def duration_from(timeline: dict) -> float:
    start = float(timeline["start"])
    end = float(timeline["end"])
    duration = round(end - start, 3)
    if duration <= 0:
        raise ValueError(f"Invalid timeline range: {start} -> {end}")
    return duration


def compile_direction(direction: dict, beat_index: dict[str, dict], event_index: dict[str, dict] | None = None) -> dict:
    """Copy allowed semantic fields, calculate only timeline duration, and add provenance."""
    required = ("shot_id", "beat_id", "timeline", "visual", "camera")
    missing = [key for key in required if key not in direction]
    if missing:
        raise ValueError(f"Shot direction {direction.get('shot_id', '<unknown>')} missing: {', '.join(missing)}")

    beat = beat_index.get(direction["beat_id"])
    if not beat:
        raise ValueError(f"Unknown beat_id: {direction['beat_id']}")

    timeline = dict(direction["timeline"])
    timeline["start"] = float(timeline["start"])
    timeline["end"] = float(timeline["end"])
    timeline["duration"] = duration_from(timeline)

    event_ids = direction.get("covered_event_ids", beat.get("event_ids", []))
    animations = [dict(item) for item in direction.get("animation", [])]
    interactions = []
    intensity_map = {"low": "subtle", "medium": "moderate", "high": "strong"}
    for animation in animations:
        animation["intensity"] = intensity_map.get(animation.get("intensity"), animation.get("intensity"))
        if not animation.get("event_id") and event_index:
            match = next((event_id for event_id in event_ids
                          if event_index.get(event_id, {}).get("action") == animation.get("action")), None)
            if match:
                animation["event_id"] = match
        if animation.get("event_id") and event_index:
            event = event_index[animation["event_id"]]
            if event.get("subject_id") and animation.get("action") == event.get("action"):
                animation["actor"] = event["subject_id"]
            if event.get("object_id"):
                animation["target"] = event["object_id"]

    if event_index:
        for event_id in event_ids:
            event = event_index.get(event_id, {})
            actor, target = event.get("subject_id"), event.get("object_id")
            interaction_type = {"narrative_setup": "companions", "pick_up": "carry", "throw": "throw"}.get(event.get("event_type") or event.get("action"))
            if interaction_type and actor and target:
                interactions.append({"type": interaction_type, "actor": actor, "target": target,
                    "event_id": event_id, "timing": "continuous"})

    graphics = [dict(item) for item in direction.get("graphics", [])]
    if event_index:
        for event_id in event_ids:
            event = event_index.get(event_id, {})
            if event.get("event_type") == "distance_to_land" and not any(item.get("type") == "distance_marker" for item in graphics):
                graphics.append({"type": "distance_marker", "content": f"{event.get('value_km', 2700):,} km", "purpose": "narrated distance to land", "timing": "continuous"})

    visual = dict(direction["visual"])
    visual["subjects"] = [dict(item) for item in visual.get("subjects", [])]
    present = {item.get("asset") for item in visual["subjects"]}
    for interaction in interactions:
        for asset in (interaction["actor"], interaction["target"]):
            if asset and asset not in present and asset.startswith("character_"):
                visual["subjects"].append({"asset": asset, "role": "secondary", "purpose": "interaction participant"})
                present.add(asset)

    return {
        "schema_version": "2.0",
        "shot_id": direction["shot_id"],
        "timeline": timeline,
        "visual": visual,
        "camera": direction["camera"],
        "animation": animations,
        "interactions": interactions,
        "graphics": graphics,
        "transition": direction.get("transition", "cut"),
        "source": {
            "beat_id": beat["beat_id"],
            "source_shot_ids": beat.get("source_shot_ids", []),
            "narration_summary": beat.get("narration_summary", ""),
            "action_event_ids": event_ids,
        },
    }


def validate_scene(scene: dict) -> None:
    if jsonschema is None:
        raise RuntimeError("jsonschema is required to validate Scene DSL. Install with: pip install jsonschema")
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=scene, schema=schema)
    timeline = scene["timeline"]
    if abs((timeline["end"] - timeline["start"]) - timeline["duration"]) > 0.01:
        raise ValueError(f"{scene['shot_id']}: duration must equal end - start")


def validate_coverage(shots: list[dict], beat_index: dict[str, dict]) -> None:
    """Ensure Shot Director neither drops narration nor creates temporal overlaps."""
    by_beat: dict[str, list[dict]] = {beat_id: [] for beat_id in beat_index}
    for shot in shots:
        beat_id = shot.get("beat_id")
        if beat_id not in by_beat:
            raise ValueError(f"Unknown beat_id: {beat_id}")
        by_beat[beat_id].append(shot)

    for beat_id, beat in beat_index.items():
        directed = sorted(by_beat[beat_id], key=lambda item: float(item["timeline"]["start"]))
        if not directed:
            raise ValueError(f"Visual beat {beat_id} has no directed shot.")
        expected_start = round(float(beat["timeline"]["start"]), 3)
        expected_end = round(float(beat["timeline"]["end"]), 3)
        cursor = expected_start
        for shot in directed:
            start = round(float(shot["timeline"]["start"]), 3)
            end = round(float(shot["timeline"]["end"]), 3)
            if abs(start - cursor) > 0.01:
                raise ValueError(f"{beat_id}: shot coverage has a gap or overlap at {cursor}s.")
            if end <= start:
                raise ValueError(f"{shot['shot_id']}: timeline end must be after start.")
            cursor = end
        if abs(cursor - expected_end) > 0.01:
            raise ValueError(f"{beat_id}: shots end at {cursor}s, expected {expected_end}s.")


def validate_action_coverage(shots: list[dict], action_graph: dict | None) -> None:
    """Critical narration actions must survive planning and direction."""
    if action_graph is None:
        return
    for event in action_graph.get("events", []):
        if event.get("importance") != "critical":
            continue
        event_id = event["event_id"]
        start, end = float(event["timeline"]["start"]), float(event["timeline"]["end"])
        covered = [shot for shot in shots if event_id in shot.get("covered_event_ids", [])
                   and float(shot["timeline"]["start"]) < end and float(shot["timeline"]["end"]) > start]
        if not covered:
            raise ValueError(f"Critical action {event_id} ({event.get('action')}) is not visually covered.")
        if event.get("action") in {"pick_up", "throw", "fall", "impact"}:
            animations = [item for shot in covered for item in shot.get("animation", [])]
            if not any(item.get("action") == event.get("action") for item in animations):
                raise ValueError(f"Critical action {event_id} must retain animation action '{event.get('action')}'.")


def compile_all(visual_plan_path: Path, directions_path: Path, output_dir: Path, action_graph_path: Path | None = None) -> list[Path]:
    plan = json.loads(visual_plan_path.read_text(encoding="utf-8"))
    directions = json.loads(directions_path.read_text(encoding="utf-8"))
    beat_index = {beat["beat_id"]: beat for beat in plan.get("beats", [])}
    shots = directions.get("shots", [])
    if not shots:
        raise ValueError("Shot Director output has no shots.")
    validate_coverage(shots, beat_index)
    action_graph = json.loads(action_graph_path.read_text(encoding="utf-8")) if action_graph_path else None
    validate_action_coverage(shots, action_graph)
    event_index = {event["event_id"]: event for event in action_graph.get("events", [])} if action_graph else None

    output_dir.mkdir(parents=True, exist_ok=True)
    result = []
    seen_ids = set()
    for direction in shots:
        scene = compile_direction(direction, beat_index, event_index)
        if scene["shot_id"] in seen_ids:
            raise ValueError(f"Duplicate shot_id: {scene['shot_id']}")
        seen_ids.add(scene["shot_id"])
        validate_scene(scene)
        output_path = output_dir / f"{scene['shot_id'].lower()}.scene.json"
        output_path.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
        result.append(output_path)
        print(f"  ✅ {scene['shot_id']} -> {output_path.name}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 3: semantic Scene DSL compiler")
    parser.add_argument("--visual-plan", required=True)
    parser.add_argument("--directions", required=True)
    parser.add_argument("--action-graph", default=None)
    parser.add_argument("--output-dir", default="scenes")
    args = parser.parse_args()
    output = compile_all(Path(args.visual_plan), Path(args.directions), Path(args.output_dir), Path(args.action_graph) if args.action_graph else None)
    print(f"✅ [Scene DSL Compiler] Wrote {len(output)} validated v2 scene(s).")


if __name__ == "__main__":
    main()
