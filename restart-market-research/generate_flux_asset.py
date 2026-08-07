#!/usr/bin/env python3
"""Generate one image asset with OpenRouter's FLUX.2 Klein 4B endpoint."""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_workspace_env() -> None:
    """Load only missing keys from the workspace .env without printing them."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip().strip("\"").strip("'")
        if name:
            os.environ.setdefault(name, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--aspect-ratio", default="16:9")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--reference", type=Path, action="append", default=[], help="Local style/reference image; may be passed up to four times.")
    parser.add_argument("--model", default="black-forest-labs/flux.2-klein-4b")
    args = parser.parse_args()

    load_workspace_env()
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_KEY")
    if not key:
        sys.exit("Set OPENROUTER_KEY or OPENROUTER_API_KEY before running this script.")
    if args.output.exists():
        sys.exit("Refusing to overwrite existing output: {}".format(args.output))
    if len(args.reference) > 4:
        sys.exit("OpenRouter image requests accept at most four reference images.")
    for reference in args.reference:
        if not reference.exists():
            sys.exit("Missing reference image: {}".format(reference))

    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "aspect_ratio": args.aspect_ratio,
        "output_format": "png",
        "n": 1,
    }
    if args.seed is not None:
        payload["seed"] = args.seed
    if args.reference:
        references = []
        for reference in args.reference:
            media_type = mimetypes.guess_type(reference.name)[0] or "image/png"
            encoded = base64.b64encode(reference.read_bytes()).decode("ascii")
            references.append({
                "type": "image_url",
                "image_url": {"url": f"data:{media_type};base64,{encoded}"},
            })
        payload["input_references"] = references
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/images",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:1200]
        sys.exit("OpenRouter image request failed (HTTP {}): {}".format(error.code, detail))

    image = (data.get("data") or [{}])[0].get("b64_json")
    if not image:
        sys.exit("OpenRouter returned no image data: {}".format(json.dumps(data)[:1200]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(base64.b64decode(image))
    usage = data.get("usage") or {}
    print("Wrote {}".format(args.output))
    if "cost" in usage:
        print("Reported cost: ${}".format(usage["cost"]))


if __name__ == "__main__":
    main()
