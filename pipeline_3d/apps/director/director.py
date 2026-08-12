"""Director LLM that outputs validated timeline JSON, never Blender Python."""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from engine.schemas.timeline import TimelineValidationError, load_timeline
from engine.shot_grammar.actions import ACTIONS
from engine.shot_grammar.cameras import CAMERA_MOVEMENTS, CAMERA_PRESETS
from engine.shot_grammar.effects import EFFECTS, ENVIRONMENTS

ROOT = Path(__file__).resolve().parents[2]
API_URL = "https://openrouter.ai/api/v1/chat/completions"


def load_dotenv_key() -> str | None:
    """Read only the supported key entry from the repository .env file."""
    dotenv = ROOT.parent / ".env"
    if not dotenv.exists():
        return None
    for line in dotenv.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.partition("=")
        if separator and key.strip() in {"OPENROUTER_API_KEY", "OPENROUTER_KEY"}:
            return value.strip().strip('"').strip("'")
    return None


def api_key() -> str:
    return os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENROUTER_KEY") or load_dotenv_key() or ""


def source_segment(path: Path, source_shot_id: str) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    for shot in payload.get("shots", []):
        if shot.get("shot_id") == source_shot_id:
            return shot
    raise ValueError(f"source shot not found: {source_shot_id}")


def call_director(prompt: str, model: str) -> dict[str, Any]:
    key = api_key()
    if not key:
        raise RuntimeError("OPENROUTER_API_KEY or OPENROUTER_KEY is not configured")
    request_payload = {
        "model": model,
        "temperature": 0.15,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a cinematic director inside a deterministic 3D production system. "
                    "You only output valid JSON matching the requested schema. Never output Blender Python, "
                    "free-form storyboard prose, unsupported grammar values, text overlays, or extra keys."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    encoded = json.dumps(request_payload).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=encoded,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            response_payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"OpenRouter request failed ({error.code}): {detail}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"OpenRouter request failed: {error.reason}") from error
    content = response_payload["choices"][0]["message"]["content"]
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    try:
        return json.loads(content)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Director returned invalid JSON: {error}") from error


def build_prompt(segment: dict[str, Any], project: str, fps: int, resolution: tuple[int, int]) -> str:
    grammar = {
        "camera_presets": sorted(CAMERA_PRESETS),
        "camera_movements": sorted(CAMERA_MOVEMENTS),
        "actions": sorted(ACTIONS),
        "environments": sorted(ENVIRONMENTS),
        "effects": sorted(EFFECTS),
    }
    schema = {
        "project": project,
        "fps": fps,
        "resolution": list(resolution),
        "shots": [{
            "id": "shot_001a",
            "start": segment["start"],
            "end": segment["end"],
            "environment": "OPEN_OCEAN",
            "camera": {"preset": "TRACKING", "movement": "FOLLOW", "target": "survivor"},
            "subjects": [
                {"id": "survivor", "asset_id": "placeholder_human_01", "role": "character", "action": "FALL"},
                {"id": "lifebuoy", "asset_id": "placeholder_lifebuoy_01", "role": "prop", "action": "IDLE"},
            ],
            "effects": ["WATER_SPLASH"],
            "narration": segment["text"],
        }],
    }
    return (
        "Create the deterministic render timeline for exactly this narration segment. "
        "You may split the segment into 2 to 4 consecutive shots for pacing, but they must cover its start/end "
        "without gaps or overlap. Preserve the narration text in every generated shot. "
        "Use only placeholder_human_01 and placeholder_lifebuoy_01. Use the supplied grammar exactly. "
        "The Phase 1 renderer supports procedural placeholders, so choose only realizable action, camera, "
        "environment, and effects. Do not ask for imagery, models, text, maps, labels, or assets outside the schema.\n\n"
        f"Source segment:\n{json.dumps(segment, ensure_ascii=False)}\n\n"
        f"Allowed grammar:\n{json.dumps(grammar)}\n\n"
        f"Required JSON shape and example field types:\n{json.dumps(schema, ensure_ascii=False)}"
    )


def write_timeline(output: Path, payload: dict[str, Any]) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    load_timeline(output)


def bind_source_segment(payload: dict[str, Any], segment: dict[str, Any], project: str, fps: int, resolution: tuple[int, int]) -> dict[str, Any]:
    """Keep timing and narration immutable while accepting visual staging."""
    if not isinstance(payload, dict):
        raise TimelineValidationError("director response must be a JSON object")
    shots = payload.get("shots")
    if not isinstance(shots, list) or not shots:
        raise TimelineValidationError("director response must contain a non-empty shots array")
    payload["project"] = project
    payload["fps"] = fps
    payload["resolution"] = list(resolution)
    for shot in shots:
        if not isinstance(shot, dict):
            raise TimelineValidationError("director response contains a non-object shot")
        shot["narration"] = segment["text"]
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a validated deterministic timeline from one narration segment")
    parser.add_argument("--source-timeline", required=True, help="Narration alignment JSON")
    parser.add_argument("--source-shot", required=True, help="Source shot ID, e.g. SHOT_01")
    parser.add_argument("--output", required=True, help="Output timeline JSON")
    parser.add_argument("--project", default="ocean_friend_directed_shot_01")
    parser.add_argument("--model", default="google/gemini-2.5-flash")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--resolution", nargs=2, type=int, default=(576, 1024))
    args = parser.parse_args()
    try:
        segment = source_segment(Path(args.source_timeline), args.source_shot)
        payload = call_director(build_prompt(segment, args.project, args.fps, tuple(args.resolution)), args.model)
        payload = bind_source_segment(payload, segment, args.project, args.fps, tuple(args.resolution))
        write_timeline(Path(args.output), payload)
        print(f"Generated and validated {args.output}")
        return 0
    except (OSError, ValueError, TimelineValidationError, RuntimeError) as error:
        print(f"error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
