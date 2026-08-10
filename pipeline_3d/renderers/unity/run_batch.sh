#!/usr/bin/env bash
# Render one semantic Scene DSL v2 clip through Unity GPU batchmode.
# Do not add -nographics: it disables Unity's framebuffer and yields blank frames.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <scene.json> <output.mp4>" >&2
  exit 2
fi
if [[ -z "${UNITY_EXECUTABLE:-}" ]]; then
  echo "UNITY_EXECUTABLE must point to the Unity batch executable." >&2
  exit 2
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
project_dir="${UNITY_PROJECT_PATH:-$script_dir/../../unity_preview}"

exec "$UNITY_EXECUTABLE" \
  -batchmode \
  -quit \
  -projectPath "$project_dir" \
  -executeMethod ProductionStudio.Engine.BatchRenderRunner.RenderFromCommandLine \
  -sceneJson "$1" \
  -outputMp4 "$2"
