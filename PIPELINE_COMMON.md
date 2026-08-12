# Common Video Production Pipeline (Blender-Centric 3D Architecture)

Last updated: 2026-08-12

This is the reusable production workflow for every video project in this workspace.

## Core Architecture

```text
SCRIPT
  |
  v
TTS MP3
  |
  v
Timeline and word alignment
  |
  v
Director LLM
  |
  v
timeline.json
  |
  +--> Asset Worker --> Asset Registry --> Hunyuan3D only when an asset is missing
  |
  +--> Animation Worker --> Animation Library and retargeting
  |
  v
Blender Scene Worker
  |
  v
Blender CLI (headless EEVEE render)
  |
  v
Shot MP4 files --> QA --> FFmpeg --> FINAL VIDEO
```

The AI layer creates and reviews structured data only. All asset processing, rigging,
animation, scene construction, rendering, and encoding are deterministic workers.

## Operating Principles

1. **Blender is the production renderer.** It runs headlessly through the Blender CLI; Unity is not part of this pipeline.
2. **The Director outputs schemas, never Blender Python.** Its output is a validated `timeline.json` containing shots, assets, actions, camera presets, and FX choices.
3. **Shot grammar constrains variation.** Cameras, actions, environments, and effects come from predefined libraries so results remain consistent rather than random.
4. **The asset registry is manifest-based.** Workers resolve assets by ID and metadata, not filename. Existing assets are reused before generation is attempted.
5. **Hunyuan3D is an asset generator only.** Generated meshes go through cleanup and validation before entering the asset library.
6. **TokenRig/SkinTokens is a rigging step.** It only runs for new characters and every rig requires skeleton, weight, and deformation validation.
7. **Animation is library-first.** The animation worker retargets, loops, blends, and bakes approved clips instead of generating new motion per video.
8. **Environments and common FX are procedural.** Blender owns ocean, terrain, sky, fog, dust, particles, lighting, and camera realization.
9. **One heavy GPU workload runs at a time.** Hunyuan3D, TokenRig, and Blender rendering must be scheduled serially on the RTX 5060 Ti 16 GB.
10. **MCP is development-only.** It may inspect or debug Blender scenes, but production workers call the Blender CLI directly.
11. **QA produces patches, not direct scene edits.** A QA failure changes `timeline.json`, then the deterministic scene worker rebuilds and rerenders the affected shot.
12. **FFmpeg owns the final assembly.** It combines approved shot MP4 files with the locked master audio and subtitles.

## Production Stages

| Stage | Name | Output |
| :---: | :--- | :--- |
| 1 | Script | Approved narration text |
| 2 | Audio master | Locked narration MP3 and background music mix |
| 3 | Alignment | Sentence and word timestamps plus subtitles |
| 4 | Direction | Validated `timeline.json` from narration and timestamps |
| 5 | Asset and animation resolution | Validated asset manifests and baked animation data |
| 6 | Scene and render | Blender scene files and shot MP4 files |
| 7 | QA and assembly | QA report, optional timeline patches, final MP4 |

## Implementation Order

1. **Phase 1 - Blender renderer:** Build `timeline.json -> Blender -> MP4` with placeholder assets.
2. **Phase 2 - Animation:** Add a standard character and animation library.
3. **Phase 3 - Rigging:** Add TokenRig/SkinTokens for newly generated characters.
4. **Phase 4 - Asset generation:** Add Hunyuan3D, cleanup, validation, and the asset registry.
5. **Phase 5 - Director:** Generate validated timelines from narration plus word timestamps.
6. **Phase 6 - QA:** Review renders, emit schema patches, and rerender only failed shots.

## Phase 1 Vertical Slice

```text
Locked MP3 and timeline
  |
  v
Hand-authored timeline.json for three shots
  |
  v
Blender Scene Worker
  |
  v
Three shot MP4 files
  |
  v
FFmpeg assembly with locked audio and subtitles
  |
  v
30-60 second proof-of-concept video
```
