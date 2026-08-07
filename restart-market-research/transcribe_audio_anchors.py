#!/usr/bin/env python3
"""Transcribe natural voice fragments so each returned phrase has real timings."""
import base64
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "prototype_vi_shot_001" / "narration_vi_30s.mp3"
OUTPUT = ROOT / "prototype_vi_shot_001" / "narration_vi_30s_phrase_anchors.json"

# Non-silent speech ranges measured from the actual MP3, not from captions.
RANGES = [
    (0.000, 1.387), (1.571, 3.301), (3.515, 4.566), (4.827, 6.587),
    (6.800, 7.752), (8.029, 9.273), (9.498, 11.753), (12.010, 14.104),
    (14.390, 15.375), (15.695, 16.469), (16.745, 19.405), (19.677, 20.199),
    (20.424, 21.805), (22.035, 24.330), (24.533, 26.698), (26.989, 27.463),
    (27.696, 30.067),
]


def load_workspace_env() -> None:
    env_path = ROOT.parent / ".env"
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip("\"").strip("'"))


def transcribe(path: Path, key: str) -> dict:
    audio = base64.b64encode(path.read_bytes()).decode("ascii")
    payload = {
        "input_audio": {"data": audio, "format": "wav"},
        "model": "openai/gpt-4o-transcribe",
        "language": "vi",
        "response_format": "json",
        "temperature": 0,
    }
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/audio/transcriptions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {error.code}: {detail}") from error


def main() -> None:
    if OUTPUT.exists():
        sys.exit(f"Refusing to overwrite existing output: {OUTPUT}")
    if not INPUT.exists():
        sys.exit(f"Missing input: {INPUT}")
    load_workspace_env()
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_KEY")
    if not key:
        sys.exit("Missing OPENROUTER_KEY or OPENROUTER_API_KEY.")

    anchors = []
    with tempfile.TemporaryDirectory(prefix="youtube-voice-anchors-") as temp_dir:
        temp = Path(temp_dir)
        for index, (start, end) in enumerate(RANGES, start=1):
            clip = temp / f"anchor_{index:02d}.wav"
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                 "-ss", str(start), "-t", str(end - start), "-i", str(INPUT),
                 "-ac", "1", "-ar", "24000", str(clip)],
                check=True,
            )
            result = transcribe(clip, key)
            anchors.append({"id": index, "start": start, "end": end, "text": result.get("text", "").strip()})
            print(f"{index:02d} {start:06.3f}–{end:06.3f}: {anchors[-1]['text']}")

    OUTPUT.write_text(json.dumps({"input": str(INPUT), "anchors": anchors}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
