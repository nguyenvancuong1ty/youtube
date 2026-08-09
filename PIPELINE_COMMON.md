# Common video production pipeline

Last updated: 2026-08-08

This is the reusable workflow for every video project in this workspace. Project-specific selections, candidates, and next actions belong in `PIPELINE_STATE.md`.

## Start a session

1. Read this file for the common workflow.
2. Read `PIPELINE_STATE.md` for the current project state.
3. Do not modify existing candidate assets unless the state explicitly identifies them as the target of a revision.
4. Use a new versioned filename for each new script or audio candidate.

## Production flow (Lean 7-Stage Architecture)

| Stage | Flow | Deliverables & Exit Condition |
| :---: | :--- | :--- |
| **1** | **Write Script** | Clean, synchronized script with hook, causal logic, fact-checked science, and word count. (`narration_vi_v1_cot.txt`) |
| **2** | **Audio Master Mix** | TTS voice rendered (Mono 48 kHz) + BGM mixed (15% volume, 4s outro fade) into single master audio. (`narration_vi_v1_cot_with_music_15pct.mp3`) |
| **3** | **Timeline & Subtitles** | Exact millisecond sentence alignment (`timeline_transcript_vi.json`) + standard UTF-8 subtitles (`captions_vi.srt`). |
| **4** | **Master Shot Manifest** | Dual-layer 1-to-1 shot plan with visual prompt, camera motion, in/out transitions, continuity, fact-checked HUD, and SFX cues (`shot_plan_stage4_rich.json` + `shot_plan_stage4.md`). |
| **5** | **Reference Pack & Art Direction** | Character anchor, 3D assets, color palette, and visual style rules frozen before generating shots. |
| **6** | **Hybrid Shot Production & Continuity** | Use `flow_video` for generative footage and `remotion_composition` for deterministic 2.5D B-roll, infographic, and still-motion; enforce frame-to-frame continuity. |
| **7** | **Assembly & Final Delivery** | Assemble clips along the timeline, overlay pre-built `captions_vi.srt` and Master Audio Mix; final QC and export MP4. |

Do not start Stage 5 until Stage 4 JSON is fully locked and validated.


## Stage 2: TTS

### Preconditions

- The script is approved as a TTS candidate and saved as UTF-8 text.
- The output filename is new. `request_local_tts.py` refuses to overwrite an existing file.
- Work from `/home/cuongdev/Documents/Youtube/` so paths below are valid.

### Check or start the local TTS service

```bash
cd /home/cuongdev/Documents/voice_video
./status-stack.sh
```

The narration service should listen on `127.0.0.1:8765`. If it is not running:

```bash
cd /home/cuongdev/Documents/voice_video
./start-stack.sh
```

Confirm it is available:

```bash
curl --fail --silent --show-error http://127.0.0.1:8765/api/voices
```

### Render a continuous narration candidate

Use the narration endpoint by default. It joins TTS chunks into a continuous audio timeline and avoids the paragraph pauses used by the standard endpoint.

```bash
python3 restart-market-research/request_local_tts.py \
  --text-file restart-market-research/production/<project>/narration_vi_<version>.txt \
  --output restart-market-research/production/<project>/narration_vi_<version>_narration.mp3 \
  --voice-index 0 \
  --rate 1.0 \
  --base-url http://127.0.0.1:8765 \
  --endpoint-path /api/tts/narration \
  --timeout-seconds 600
```

Current default voice: `voice-index 0`, `Nhỏ Ngọt Ngào`.

Use `/api/tts` only when intentional paragraph pauses are required. Record any non-default voice index, rate, or endpoint in `PIPELINE_STATE.md`.

### Validate the output

```bash
ffprobe -v error \
  -show_entries format=filename,duration,size \
  -show_entries stream=codec_name,sample_rate,channels \
  -of default=noprint_wrappers=1 \
  restart-market-research/production/<project>/narration_vi_<version>_narration.mp3

sha256sum restart-market-research/production/<project>/narration_vi_<version>_narration.mp3
```

Listen through the entire file. Check pronunciation, pacing, sentence endings, repeated or missing phrases, clipping, silence gaps, and that the audio duration suits the intended video length.

### Update project state

For every TTS candidate, add to `PIPELINE_STATE.md`:

- Script and audio paths
- Duration and SHA-256
- Voice name/index, rate, endpoint, and task ID when available
- Listening-QC result and any issue found
- Whether it is a candidate or the selected `MASTER`

Only a reviewed, approved pair can move to stage 3.

## Stages 3 & 4: Automated Timeline Transcription & Shot Planning

Run the unified production packager CLI to execute Stages 1, 2, 3, and 4 in one automated pass:

```bash
python3 restart-market-research/create_production_package.py \
  --project-name "<project>" \
  --title "<Project Title VI>" \
  --script-file "path/to/script.txt" \
  --music-file "/home/cuongdev/Documents/Youtube/music.mp4" \
  --music-volume 0.15
```


### Stage outputs generated:
1. **Stage 1**: `narration_vi_v1_cot.txt` (Clean script text with word count)
2. **Stage 2**: `narration_vi_v1_cot_narration.mp3` & `narration_vi_v1_cot_with_music_15pct.mp3` (Normalized Mono 48 kHz + 15% BGM mix)
3. **Stage 3**: `timeline_transcript_vi.json` & `captions_vi.srt` (Exact sentence-aligned timestamps)
4. **Stage 4**: Dual-layer Shot Plan:
   - `shot_plan_stage4_rich.json` (Machine-readable source of truth with camera, transitions, HUD, SFX)
   - `shot_plan_stage4.md` (Human-readable preview dashboard)

## Stage 5: Reference Asset Pack & Art Direction

Run the Stage 5 Reference Packager to freeze style, palette, and the 3 core anchors:

```bash
python3 restart-market-research/generate_stage5_reference_pack.py \
  --project-name "<project>" \
  --title "<Project Title VI>" \
  --theme "Extreme environmental setting description" \
  --character "Funny young man with messy brown hair and round glasses" \
  --threat "Physical or biological threat description" \
  --primary-bg "#040d1a" \
  --accent "#ff6b35" \
  --hud "#00f5d4"
```

### Stage 5 outputs generated:
1. `STAGE_5_ASSET_REFERENCE.md` (Art style, 5-color palette, 3 anchor specifications)
2. `assets/` folder with frozen anchor reference assets (`character_friend_anchor.jpg`, `threat_entity_anchor.jpg`, `environment_anchor.jpg`)
3. Updates project `STATE.md` to ready for Stage 6.

## Stage 6: Canonical Renderer Routes

Use only two primary routes in each project's `execution_plan.json`:

1. `flow_video`: Google Flow footage for scenes that need generated natural motion. Select a 4/6/8/10-second source bucket, then record `trim_out` to preserve the exact narration timeline.
2. `remotion_composition`: deterministic React/Remotion render with one `composition_mode`: `2p5d_broll`, `infographic`, or `still_motion`.

FFmpeg remains an assembly utility for audio, subtitle, encoding, and final muxing. Do not create a separate FFmpeg visual-production route.

## Handoff rules

- Keep `PIPELINE_COMMON.md` generic and reusable.
- Keep `PIPELINE_STATE.md` current and project-specific.
- Record the next concrete action whenever a stage changes.
- Preserve older candidates; do not silently replace them.

