#!/usr/bin/env python3
"""Attach local Whisper token timings to the canonical narration timeline."""
import argparse
import json
import re
from pathlib import Path


def token_words(whisper: dict) -> list[dict]:
    words = []
    current = None
    def flush() -> None:
        nonlocal current
        if current and re.search(r"[\wÀ-ỹ]", current["text"], re.UNICODE):
            current["text"] = re.sub(r"[^\wÀ-ỹ]+", "", current["text"], flags=re.UNICODE)
            if current["text"]:
                words.append(current)
        current = None
    for segment in whisper.get("transcription", []):
        for token in segment.get("tokens", []):
            offsets = token.get("offsets")
            if not offsets:
                continue
            raw = token.get("text", "")
            if raw.strip() in {"_BEG_", "_TT_"}: continue
            # Whisper's Vietnamese BPE can split a word into several tokens.
            # A leading whitespace is the reliable word boundary.
            if raw[:1].isspace(): flush()
            piece = raw.strip()
            if not piece: continue
            if current is None:
                current = {"text": piece, "start": offsets["from"] / 1000, "end": offsets["to"] / 1000}
            else:
                current["text"] += piece
                current["end"] = offsets["to"] / 1000
    flush()
    return words


def attach(timeline: dict, whisper: dict) -> dict:
    words = token_words(whisper)
    if not words:
        raise ValueError("Whisper JSON contains no token timestamps. Run whisper-cli with -ojf and -ml 1.")
    result = dict(timeline)
    attached = 0
    new_shots = []
    for shot in timeline.get("shots", []):
        start, end = float(shot["start"]), float(shot["end"])
        shot_words = [word for word in words if word["end"] > start - .05 and word["start"] < end + .05]
        item = dict(shot)
        item["words"] = shot_words
        item["timestamp_precision"] = "whisper_token_alignment"
        attached += len(shot_words)
        new_shots.append(item)
    result["shots"] = new_shots
    result["word_timestamps"] = {"source": "whisper.cpp", "precision": "token_alignment", "count": attached}
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Attach Whisper word timestamps to a timeline transcript")
    parser.add_argument("--timeline", required=True); parser.add_argument("--whisper-json", required=True); parser.add_argument("--output", required=True)
    args = parser.parse_args()
    timeline = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    whisper = json.loads(Path(args.whisper_json).read_text(encoding="utf-8"))
    aligned = attach(timeline, whisper)
    Path(args.output).write_text(json.dumps(aligned, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ [Word Alignment] Saved {aligned['word_timestamps']['count']} timestamps: {args.output}")


if __name__ == "__main__": main()
