#!/usr/bin/env python3
"""Stage 0 — transcript-aligned Action Extractor.

Produces an engine-neutral Action Graph.  Events are evidence from the voice,
not camera suggestions.  When a transcript lacks ASR word timings we estimate
word boundaries inside each timed transcript segment and label the result
accordingly; callers can replace those estimates with real ASR words later.
"""
import argparse
import json
import re
from pathlib import Path

from openrouter_client import call_openrouter


SYSTEM = """You extract visual ground truth from a timed Vietnamese narration.
Return JSON only. Extract subjects, actions, objects, destination/environment,
spatial relations, quantities and time. Critical means that omitting the event
would change what the voice says. Never output camera, shot, renderer, lens,
coordinates, or visual style. Split a causal action into pick_up, throw, fall,
and impact when the wording entails those stages. Every event needs a timeline
within one supplied transcript segment and a concise visual_requirement. Also
extract critical narrative_setup and timestamped factual constraints such as a
distance. Use subject_id/object_id canonical ids: character_you and
character_friend when applicable."""


def canonical_entity(value: str | None) -> str | None:
    text = (value or "").lower().strip()
    if text in {"you", "bạn", "narrator", "protagonist", "character_you"}:
        return "character_you"
    if any(word in text for word in ("friend", "bạn", "cốt", "victim", "character_friend")):
        return "character_friend"
    return value.replace(" ", "_") if value else None

ACTION_WORDS = {
    "bốc": "pick_up", "nhấc": "pick_up", "ném": "throw", "quăng": "throw",
    "rơi": "fall", "lao": "fall", "chạm": "impact", "đập": "impact",
    "bơi": "swim", "trôi": "float", "chìm": "descend", "bay": "fly",
    "xoay": "rotate", "quay": "rotate", "bơi thành": "orbit",
}


def words_for(segment: dict) -> list[dict]:
    """Use real ASR words when present, otherwise make explicitly-estimated words."""
    supplied = segment.get("words") or segment.get("word_timestamps")
    if supplied:
        return [{"text": w.get("text", w.get("word", "")), "start": float(w["start"]), "end": float(w["end"])} for w in supplied]
    tokens = re.findall(r"[\wÀ-ỹ]+", segment.get("text", ""), flags=re.UNICODE)
    start, end = float(segment["start"]), float(segment["end"])
    span = (end - start) / max(1, len(tokens))
    return [{"text": token, "start": round(start + i * span, 3), "end": round(start + (i + 1) * span, 3)} for i, token in enumerate(tokens)]


def event(event_id: str, shot: dict, action: str, start: float, end: float, *, subject="friend", obj="victim", destination=None, environment=None, magnitude=None, inferred=False) -> dict:
    return {
        "event_id": event_id, "source_shot_ids": [shot["shot_id"]],
        "timeline": {"start": round(start, 3), "end": round(max(end, start + 0.08), 3)},
        "subject": subject, "action": action, "object": obj,
        "destination": destination, "environment": environment,
        "spatial_relation": "toward_destination" if destination else None,
        "magnitude": magnitude, "importance": "critical",
        "inferred": inferred,
        "visual_requirement": f"Show {action.replace('_', ' ')} as a visible story action.",
    }


def offline_extract(timeline: dict, indices: list[int] | None = None) -> dict:
    shots = timeline.get("shots", []) if indices is None else [timeline["shots"][i] for i in indices]
    events, entities = [], [{"id": "friend", "kind": "person"}, {"id": "victim", "kind": "person"}]
    sequence = 1
    for shot in shots:
        text = shot.get("text", "").lower()
        start, end = float(shot["start"]), float(shot["end"])
        found = [action for token, action in ACTION_WORDS.items() if token in text]
        for action in dict.fromkeys(found):
            duration = max(0.35, (end - start) * 0.22)
            position = start + (end - start) * (len(events) % 3 + 1) / 5
            events.append(event(f"EVT_{sequence:03d}", shot, action, position, min(end, position + duration), destination="ocean" if "đại dương" in text or "nước" in text else None, environment="open_ocean" if "đại dương" in text or "nước" in text else None, magnitude={"distance_to_land_km": 2700} if "2.700" in text or "2700" in text else None))
            sequence += 1
        # Throwing into an ocean entails a visible trajectory and water arrival.
        if "ném" in text and ("đại dương" in text or "nước" in text):
            pivot = start + (end - start) * 0.72
            for action, a, b in (("fall", pivot, pivot + (end - pivot) * .52), ("impact", pivot + (end - pivot) * .52, end)):
                events.append(event(f"EVT_{sequence:03d}", shot, action, a, b, subject="victim", obj="water", destination="ocean", environment="open_ocean", inferred=True))
                sequence += 1
    return {"action_graph_version": "1.0", "timestamp_precision": "estimated_from_segment", "entities": entities, "events": events}


def validate(graph: dict, timeline: dict) -> None:
    shot_ranges = {s["shot_id"]: (float(s["start"]), float(s["end"])) for s in timeline.get("shots", [])}
    ids = set()
    for item in graph.get("events", []):
        if item.get("event_id") in ids: raise ValueError("Duplicate action event id")
        ids.add(item.get("event_id"))
        if item.get("importance") not in {"critical", "supporting", "decorative"}: raise ValueError("Invalid event importance")
        a, b = item["timeline"]["start"], item["timeline"]["end"]
        if b <= a: raise ValueError(f"{item['event_id']}: invalid time range")
        for source in item.get("source_shot_ids", []):
            s, e = shot_ranges[source]
            if a < s - .01 or b > e + .01: raise ValueError(f"{item['event_id']}: outside {source}")


def normalise_graph(graph: dict) -> dict:
    """Accept common model synonyms only at the extraction boundary."""
    priority = {"high": "critical", "essential": "critical", "required": "critical",
                "medium": "supporting", "low": "decorative"}
    for index, item in enumerate(graph.get("events", []), start=1):
        item["importance"] = priority.get(str(item.get("importance", "critical")).lower(), item.get("importance", "critical"))
        item.setdefault("event_id", f"EVT_{index:03d}")
        if "timeline" not in item:
            start = item.pop("start", item.pop("start_time", item.pop("time_start", None)))
            end = item.pop("end", item.pop("end_time", item.pop("time_end", None)))
            if start is not None and end is not None:
                item["timeline"] = {"start": start, "end": end}
        if "source_shot_ids" not in item and item.get("source_shot_id"):
            item["source_shot_ids"] = [item.pop("source_shot_id")]
        item["subject_id"] = canonical_entity(item.get("subject_id") or item.get("subject"))
        item["object_id"] = canonical_entity(item.get("object_id") or item.get("object"))
        if item.get("action") == "arrive" and "nemo" in str(item.get("destination", "")).lower():
            item["event_type"] = "location_arrival"
            item["subject_id"] = "character_friend"
    return graph


def derive_narrative_facts(graph: dict, timeline: dict) -> dict:
    """Preserve timed setup and quantities that are not physical actions."""
    seen = {item.get("event_type") or item.get("action") for item in graph.get("events", [])}
    existing_ids = {item.get("event_id") for item in graph.get("events", [])}
    def derived_id(prefix: str) -> str:
        index = 1
        while f"{prefix}_{index:03d}" in existing_ids:
            index += 1
        value = f"{prefix}_{index:03d}"
        existing_ids.add(value)
        return value
    additions = []
    for shot in timeline.get("shots", []):
        text = shot.get("text", "").lower()
        words = words_for(shot)
        if "narrative_setup" not in seen and ("tình anh em" in text or "thắt chặt" in text):
            cutoff = next((float(w["start"]) for w in words if w["text"].lower().strip(".,?!") in {"bốc", "bóc", "nhấc", "ném"}), float(shot["end"]))
            additions.append({"event_id": derived_id("SETUP"), "event_type": "narrative_setup", "source_shot_ids": [shot["shot_id"]],
                "timeline": {"start": float(shot["start"]), "end": cutoff}, "subject": "you", "object": "best friend",
                "subject_id": "character_you", "object_id": "character_friend", "relationship": "friends", "tone": "playful_ominous",
                "importance": "critical", "inferred": False, "visual_requirement": "Show two friends and the narrator's playful, ominous intention; do not invent a location."})
        if "distance_to_land" not in seen and ("2.700" in text or "2700" in text):
            numeric = [w for w in words if re.search(r"2[,.]?700|2700|km", w["text"], re.I)]
            if numeric:
                additions.append({"event_id": derived_id("FACT"), "event_type": "distance_to_land", "source_shot_ids": [shot["shot_id"]],
                    "timeline": {"start": float(numeric[0]["start"]), "end": float(numeric[-1]["end"])}, "value_km": 2700,
                    "importance": "critical", "inferred": False, "visual_requirement": "Show that land is 2,700 km away at the moment the distance is narrated."})
        if "location_arrival" not in seen and ("point nemo" in text or "pornemo" in text):
            location_words = [w for w in words if "nemo" in w["text"].lower() or "porno" in w["text"].lower()]
            if location_words:
                additions.append({"event_id": derived_id("LOC"), "event_type": "location_arrival", "source_shot_ids": [shot["shot_id"]],
                    "timeline": {"start": float(location_words[0]["start"]), "end": float(location_words[-1]["end"])},
                    "subject": "best friend", "subject_id": "character_friend", "destination": "Point Nemo",
                    "importance": "critical", "inferred": False, "visual_requirement": "Show the friend isolated at Point Nemo."})
    graph["events"].extend(additions)
    return graph


def derive_throw_consequences(graph: dict, timeline: dict) -> dict:
    """Make causally-entailing water arrival visible even if the model omits it."""
    ranges = {shot["shot_id"]: float(shot["end"]) for shot in timeline.get("shots", [])}
    existing = {(item.get("action"), tuple(item.get("source_shot_ids", []))) for item in graph.get("events", [])}
    next_id = len(graph.get("events", [])) + 1
    derived = []
    for item in graph.get("events", []):
        source = tuple(item.get("source_shot_ids", []))
        if item.get("action") != "throw" or ("fall", source) in existing or ("impact", source) in existing:
            continue
        end = ranges.get(source[0], float(item["timeline"]["end"]))
        start = float(item["timeline"]["end"])
        midpoint = round(start + max(.1, end - start) * .55, 3)
        for action, a, b in (("fall", start, midpoint), ("impact", midpoint, end)):
            derived.append({"event_id": f"EVT_{next_id:03d}", "source_shot_ids": list(source),
                "timeline": {"start": round(a, 3), "end": round(max(a + .08, b), 3)},
                "subject": item.get("object", "victim"), "action": action, "object": "water",
                "destination": item.get("destination", "ocean"), "environment": item.get("environment", "open_ocean"),
                "spatial_relation": "toward_destination", "magnitude": None, "importance": "critical",
                "inferred": True, "visual_requirement": f"Show the thrown subject {action.replace('_', ' ')} into water."})
            next_id += 1
    graph["events"].extend(derived)
    return graph


def clamp_to_source_ranges(graph: dict, timeline: dict) -> dict:
    ranges = {shot["shot_id"]: (float(shot["start"]), float(shot["end"])) for shot in timeline.get("shots", [])}
    for item in graph.get("events", []):
        source_ranges = [ranges[source] for source in item.get("source_shot_ids", []) if source in ranges]
        if not source_ranges or "timeline" not in item:
            continue
        start = max(low for low, _ in source_ranges)
        end = min(high for _, high in source_ranges)
        item["timeline"]["start"] = round(max(start, float(item["timeline"]["start"])), 3)
        item["timeline"]["end"] = round(min(end, float(item["timeline"]["end"])), 3)
        if item["timeline"]["end"] <= item["timeline"]["start"]:
            item["timeline"]["end"] = round(min(end, item["timeline"]["start"] + .08), 3)
    return graph


def extract(timeline: dict, indices: list[int] | None, offline: bool) -> dict:
    if offline: return offline_extract(timeline, indices)
    shots = timeline.get("shots", []) if indices is None else [timeline["shots"][i] for i in indices]
    prepared = [{**shot, "words": words_for(shot)} for shot in shots]
    prompt = """Extract an Action Graph from these timed transcript segments.
Return exactly this JSON contract:
{
  "action_graph_version":"1.0", "entities":[], "events":[{
    "event_id":"EVT_001", "source_shot_ids":["SHOT_001"],
    "timeline":{"start":0.0,"end":1.0}, "subject":"friend",
    "action":"throw", "object":"victim", "destination":"ocean",
    "environment":"open_ocean", "spatial_relation":"toward_destination",
    "magnitude":null, "importance":"critical", "inferred":false,
    "visual_requirement":"Show the thrown victim moving toward the ocean."
  }]}
Timeline start/end MUST be numeric seconds copied from the supplied word timing.
""" + json.dumps(prepared, ensure_ascii=False, indent=2)
    graph = normalise_graph(call_openrouter(prompt, SYSTEM, model="google/gemini-3.6-flash", temperature=.0))
    scoped_timeline = {"shots": shots}
    graph = normalise_graph(
        clamp_to_source_ranges(
            derive_narrative_facts(derive_throw_consequences(graph, scoped_timeline), scoped_timeline), scoped_timeline
        )
    )
    graph["timestamp_precision"] = "word_alignment" if all(shot.get("words") or shot.get("word_timestamps") for shot in shots) else "estimated_from_segment"
    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 0: transcript-aligned Action Extractor")
    parser.add_argument("--timeline", required=True); parser.add_argument("--shots", type=int, nargs="+", default=None)
    parser.add_argument("--offline", action="store_true"); parser.add_argument("--output", default="action_graph.json")
    args = parser.parse_args(); timeline = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    graph = extract(timeline, args.shots, args.offline); validate(graph, timeline)
    Path(args.output).write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ [Action Extractor] Saved {len(graph.get('events', []))} event(s): {args.output}")

if __name__ == "__main__": main()
