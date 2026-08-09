#!/usr/bin/env python3
"""Submit text to the local TTS service, wait for completion, and save its MP3."""
import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def get_json(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def normalize_audio(audio_bytes, output_path):
    """Rebuild a single monotonic audio timeline from malformed TTS MP3 chunks."""
    temporary_path = output_path.with_name("." + output_path.stem + ".normalizing.mp3")
    decode_command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "fatal",
        "-fflags",
        "+genpts",
        "-i",
        "pipe:0",
        "-map",
        "0:a:0",
        "-ac",
        "1",
        "-ar",
        "48000",
        "-f",
        "s16le",
        "pipe:1",
    ]
    encode_command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "s16le",
        "-ar",
        "48000",
        "-ac",
        "1",
        "-i",
        "pipe:0",
        "-c:a",
        "libmp3lame",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-write_xing",
        "0",
        "-y",
        str(temporary_path),
    ]
    try:
        decoded = subprocess.run(
            decode_command,
            input=audio_bytes,
            stdout=subprocess.PIPE,
            check=True,
        ).stdout
        subprocess.run(encode_command, input=decoded, check=True)
        temporary_path.replace(output_path)
    except (OSError, subprocess.CalledProcessError) as error:
        temporary_path.unlink(missing_ok=True)
        sys.exit("TTS audio normalization failed: {}".format(error))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--voice-index", type=int, default=0)
    parser.add_argument("--rate", default="1.0")
    parser.add_argument("--base-url", default="http://127.0.0.1:8765")
    parser.add_argument(
        "--endpoint-path",
        default="/api/tts",
        help="TTS route to call (default: /api/tts; use /api/tts/narration for continuous narration).",
    )
    parser.add_argument("--timeout-seconds", type=int, default=180)
    args = parser.parse_args()
    if args.output.exists():
        sys.exit("Refusing to overwrite existing output: {}".format(args.output))

    text = args.text_file.read_text(encoding="utf-8").strip()
    payload = json.dumps({"text": text, "voice_index": args.voice_index, "rate": args.rate}).encode("utf-8")
    request = urllib.request.Request(
        args.base_url.rstrip("/") + "/" + args.endpoint_path.lstrip("/"),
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
            normalize_audio(audio_bytes, args.output)
            print("Wrote normalized {} (task {})".format(args.output, job_id))
            return
        if job.get("state") == "error":
            sys.exit("TTS failed: {}".format(job.get("error") or job.get("message")))
        time.sleep(1)
    sys.exit("Timed out waiting for TTS task {}.".format(job_id))


if __name__ == "__main__":
    main()
