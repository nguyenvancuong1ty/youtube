"""Controlled adapter for separately installed deterministic worker runtimes."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path


class ExternalWorkerError(RuntimeError):
    """Raised when a configured external worker fails."""


def invoke(command: str, request: dict, output_path: Path) -> None:
    """Run a configured worker with a JSON request; never discovers or installs it."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    request_path = output_path.with_suffix(output_path.suffix + ".request.json")
    request_path.write_text(json.dumps(request, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run([command, "--request", str(request_path), "--output", str(output_path)], check=True)
    if not output_path.exists():
        raise ExternalWorkerError(f"external worker created no output: {output_path}")
