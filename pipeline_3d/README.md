# Cinematic Engine

Deterministic Blender-based 3D video pipeline. Production does not require MCP,
Hunyuan3D, or TokenRig to be installed on the orchestration machine.

## Phase 1

Phase 1 turns a validated `timeline.json` into one MP4 per shot using Blender in
background mode. The included Ocean Friend project uses procedural placeholder
assets, so it can validate scene construction, cameras, lighting, and encoding
before an asset library is available.

## Layout

```text
apps/           CLI entry points
engine/         schemas and constrained shot grammar
workers/        deterministic Blender, asset, rig, and animation workers
assets/         registry manifests; generated media remains untracked
animations/     approved animation library; media remains untracked
projects/       checked-in timeline specifications
scenes/         generated Blender files (ignored)
renders/        generated video files (ignored)
```

## Render-machine setup

Install Blender and FFmpeg on the rendering machine and make both executables
available through `PATH`, or pass absolute paths through CLI flags. Use Python
3.11 or newer. No Python packages are required for Phase 1. Generated media is
ignored by Git, so copy the locked master MP3 into the matching production path
before running `assemble`.

```powershell
python -m apps.orchestrator.main validate --timeline projects/ocean_friend_phase1/timeline.json
python -m apps.orchestrator.main render --timeline projects/ocean_friend_phase1/timeline.json --blender blender
python -m apps.orchestrator.main assemble --timeline projects/ocean_friend_phase1/timeline.json --ffmpeg ffmpeg
```

For a local scene/import smoke test on a low-power machine, render one selected
frame at 25% output resolution:

```powershell
python -m apps.orchestrator.main render --timeline projects/ocean_friend_directed_shot_01/timeline.json --shots shot_01_01 --preview --force
```

`render` creates `scenes/<project>/` and `renders/<project>/shots/`.
`assemble` reads the approved shot clips and writes `renders/<project>/final.mp4`.
Phase 1 muxes the master audio. Subtitle burn-in is deferred to the QA/assembly
phase, once approved caption styling is defined.

## External Workers

`asset`, `rig`, and `animation` workers are explicit adapters, not LLM agents.
They accept JSON requests and invoke locally configured external commands only
when the corresponding phase is enabled. Hunyuan3D and TokenRig/SkinTokens are
therefore installed and executed solely on the dedicated render/worker machine.

## Directing One Segment

The Director uses `OPENROUTER_API_KEY` (or the legacy `OPENROUTER_KEY`) from the
process environment or repository `.env`. It emits a validated timeline, not a
free-form storyboard. For the first Ocean Friend narration segment:

```powershell
python -m apps.director.director `
  --source-timeline ../restart-market-research/production/ocean_friend_vi/timeline_transcript_vi.json `
  --source-shot SHOT_01 `
  --output projects/ocean_friend_directed_shot_01/timeline.json
```

## Production Contract

- The Director produces `timeline.json`; it never emits Blender Python.
- Camera, action, environment, and FX values are constrained by shot grammar.
- Blender worker converts the schema to a scene deterministically.
- QA changes the timeline through a patch; the worker rebuilds the affected shot.

## Phase 1 Grammar

The grammar is intentionally broader than the initial Ocean Friend timeline.
Every value below is accepted by schema validation and has a deterministic
placeholder realization in the Blender worker. Phase 2 replaces proxy character
motion with the animation library; Phase 3-4 replace placeholder geometry with
rigged and generated assets.

- Camera sizes: `EXTREME_WIDE`, `ESTABLISHING_WIDE`, `FULL_SHOT`, `COWBOY`, `MEDIUM`, `CLOSEUP`, `EXTREME_CLOSEUP`.
- Camera angles: `LOW_ANGLE`, `HIGH_ANGLE`, `TOP_DOWN`, `BIRD_EYE`, `WORM_EYE`, `DUTCH_ANGLE`.
- Subject relation: `FIRST_PERSON`, `POINT_OF_VIEW`, `OVER_SHOULDER`, `TRACKING`, `OBJECT_FOLLOW`.
- Camera moves: `DOLLY_IN`, `DOLLY_OUT`, `DOLLY_ZOOM`, `ORBIT`, `PAN_LEFT`, `PAN_RIGHT`, `TILT_UP`, `TILT_DOWN`.
- Actions: idle, locomotion, reaction, interaction, swimming, falling, and death states, represented by the `ACTIONS` set in `engine/shot_grammar/actions.py`.
- Environments: ocean, coast, beach, desert, mountain, forest, city, interior, industrial, space, underwater, and void.
- Effects: atmosphere, weather, water, fire, debris, sparks, lighting, and post-process effects, represented by the `EFFECTS` set in `engine/shot_grammar/effects.py`.
