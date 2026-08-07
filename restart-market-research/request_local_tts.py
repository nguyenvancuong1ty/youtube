#!/usr/bin/env python3
"""Submit text to the local TTS service, wait for completion, and save its MP3."""
import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path


def get_json(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--voice-index", type=int, default=0)
    parser.add_argument("--rate", default="1.0")
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args()
    if args.output.exists():
        sys.exit("Refusing to overwrite existing output: {}".format(args.output))

    text = args.text_file.read_text(encoding="utf-8").strip()
    payload = json.dumps({"text": text, "voice_index": args.voice_index, "rate": args.rate}).encode("utf-8")
    request = urllib.request.Request(
        args.base_url.rstrip("/") + "/api/tts",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        job = json.load(response)
    job_id = job["id"]
    deadline = time.monotonic() + args.timeout_seconds
    while time.monotonic() < deadline:
        job = get_json(args.base_url.rstrip("/") + "/api/jobs/" + job_id)
        if job.get("state") == "done":
            audio_url = job.get("result", {}).get("audio_url")
            if not audio_url:
                sys.exit("TTS completed without audio_url.")
            with urllib.request.urlopen(args.base_url.rstrip("/") + audio_url, timeout=60) as response:
                audio_bytes = response.read()
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_bytes(audio_bytes)
            print("Wrote {} (task {})".format(args.output, job_id))
            return
        if job.get("state") == "error":
            sys.exit("TTS failed: {}".format(job.get("error") or job.get("message")))
        time.sleep(1)
    sys.exit("Timed out waiting for TTS task {}.".format(job_id))


if __name__ == "__main__":
    main()
