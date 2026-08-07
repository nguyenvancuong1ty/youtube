#!/usr/bin/env python3
"""Create a timestamped transcription through OpenRouter without exposing keys."""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_workspace_env() -> None:
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip("\"").strip("'"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--language", default="vi")
    parser.add_argument("--model", default="openai/whisper-large-v3")
    parser.add_argument("--response-format", default="verbose_json")
    args = parser.parse_args()
    if args.output.exists():
        sys.exit(f"Refusing to overwrite existing output: {args.output}")
    if not args.input.exists():
        sys.exit(f"Missing input: {args.input}")

    load_workspace_env()
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_KEY")
    if not key:
        sys.exit("Set OPENROUTER_KEY or OPENROUTER_API_KEY in the workspace .env.")
    audio = base64.b64encode(args.input.read_bytes()).decode("ascii")
    payload = {
        "input_audio": {"data": audio, "format": args.input.suffix.lstrip(".")},
        "model": args.model,
        "language": args.language,
        "response_format": args.response_format,
        "temperature": 0,
    }
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/audio/transcriptions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:1200]
        sys.exit(f"OpenRouter transcription failed (HTTP {error.code}): {detail}")
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {args.output}")
    if isinstance(result, dict) and isinstance(result.get("usage"), dict) and "cost" in result["usage"]:
        print(f"Reported cost: ${result['usage']['cost']}")


if __name__ == "__main__":
    main()
