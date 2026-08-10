# Unity semantic batch renderer

`BatchRenderRunner` renders Scene DSL v2 directly in Unity batchmode. It builds
primitive preview geometry, lets `SemanticSceneBuilder` resolve all spatial
parameters, renders PNG frames, then uses FFmpeg to create the MP4.

```bash
export UNITY_EXECUTABLE=/path/to/Unity
./renderers/unity/run_batch.sh /path/to/shot_001.scene.json /path/to/shot_001.mp4
```

The default Unity project is `pipeline_3d/unity_preview`. To use an existing
production Unity project instead, set `UNITY_PROJECT_PATH` to that project.

For the queue worker:

```bash
export UNITY_EXECUTABLE=/path/to/Unity
export UNITY_PROJECT_PATH=/path/to/unity-project
RENDERER=unity node agents/3_queue_orchestrator.js /path/to/scenes_v2 /path/to/clips_unity
```
