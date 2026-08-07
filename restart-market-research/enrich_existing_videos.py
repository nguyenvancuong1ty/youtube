#!/usr/bin/env python3
"""Add duration and language metadata to an existing review CSV without repeating search calls."""
import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API_ROOT = "https://www.googleapis.com/youtube/v3/videos"
DURATION = re.compile(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")


def batches(values, size=50):
    for offset in range(0, len(values), size):
        yield values[offset:offset + size]


def seconds(value):
    match = DURATION.match(value or "")
    if not match:
        return ""
    hours, minutes, secs = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + secs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY before running this script.")

    with args.input.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
        input_fields = source.seek(0) or next(csv.reader(source))
    video_ids = sorted({row["video_id"] for row in rows if row.get("video_id")})
    metadata = {}
    for number, group in enumerate(batches(video_ids), start=1):
        params = urllib.parse.urlencode({
            "part": "snippet,contentDetails",
            "id": ",".join(group),
            "key": key,
        })
        with urllib.request.urlopen(API_ROOT + "?" + params, timeout=30) as response:
            data = json.load(response)
        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            detail = item.get("contentDetails", {})
            duration = detail.get("duration", "")
            length_seconds = seconds(duration)
            metadata[item["id"]] = {
                "duration_iso8601": duration,
                "duration_seconds": length_seconds,
                "video_length_bucket": "under_4_minutes" if length_seconds != "" and length_seconds < 240 else "4_minutes_or_more",
                "default_audio_language": snippet.get("defaultAudioLanguage", ""),
                "default_language": snippet.get("defaultLanguage", ""),
                "made_for_kids": detail.get("madeForKids", ""),
            }
        print("Enriched batch {}/{}".format(number, (len(video_ids) + 49) // 50), file=sys.stderr)

    extra_fields = ["duration_iso8601", "duration_seconds", "video_length_bucket", "default_audio_language", "default_language", "made_for_kids"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=input_fields + extra_fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, **metadata.get(row["video_id"], {})})
    print("Wrote {} rows with metadata for {} videos to {}".format(len(rows), len(metadata), args.output))


if __name__ == "__main__":
    main()
