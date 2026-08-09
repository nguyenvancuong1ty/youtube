# Project Production State: Ocean Friend VI

**Directory**: `restart-market-research/production/ocean_friend_vi/`  
**Last Updated**: 2026-08-08  
**Current Stage**: Stage 6 Engine Ready -> Hybrid production graph ready for pilot render

---

## 1. Master Candidate Selection

| Asset Type | Selected File | Metrics / Settings | SHA-256 Checksum | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Master Script** | `narration_vi_v2_cot.txt` | 948 words (100% synchronized "thằng cốt") | `88e7b99c824c...` | `MASTER` |
| **Master Voice** | `narration_vi_v2_cot_narration.mp3` | 224.112s, Mono 48kHz, 192k MP3 | `f09dffd0fe8e809089078f589b25340dd1a0f973077d32a4316d8e039aa00b05` | `MASTER` |
| **Master Mix (BGM)** | `narration_vi_v2_cot_with_music_15pct.mp3` | Voice 100% + BGM 15% (`music.mp4`), 224.136s | `2ef86d428b67204a0e32b7fc279a5ba35748c2ee71b472505a0caf5b0c903605` | `MASTER` |

---

## 2. Stage 3: Timeline & Subtitle Assets

* **Timeline Transcription JSON**: `timeline_transcript_vi.json`
  * Total duration: `224.11` seconds
  * Discrete sentences: `54` sentences
  * Exact audio start/end boundaries measured.
* **Standard Subtitle SRT**: `captions_vi.srt`
  * Standard UTF-8 subtitles with millisecond timecodes.

---

## 3. Stage 4: Shot Breakdown Manifests

* **Machine-Readable Source of Truth**: `shot_plan_stage4_rich.json`
  * Total shots: `54` shots (~4.15s average per shot)
  * Schema per shot: `shot_id`, `start`, `end`, `duration`, `voice_text`, `visual_action`, `start_frame`, `end_frame`, `camera_motion`, `transition_in`, `transition_out`, `continuity_prev`, `continuity_next`, `hud_graphic`, `sfx_cue`.
* **Human-Readable Preview Dashboard**: `shot_plan_stage4.md`
  * Formatted markdown table for review and director auditing.

---

## 4. Stage 6: Hybrid Execution Plan

* `execution_plan.json` assigns the 54 timeline-locked shots to two canonical routes: 19 `flow_video` shots and 35 `remotion_composition` shots. Remotion modes are `2p5d_broll`, `infographic`, and `still_motion`.
* Flow clips use only the supported 4/6/8/10-second source buckets; `trim_out` records the exact removal needed to preserve the narration timeline.
* Character-performance shots default to cutout compositing, avoiding repeated human-video generation and preserving the frozen Stage 5 character anchor.
* The six existing Flow clips remain benchmark candidates and must not be overwritten during the hybrid pilot.
* `atlas-motion-engine` now exposes the `OceanShot` Remotion composition. Production Studio renders a non-destructive MP4 candidate per Remotion node; Promote explicitly backs up and replaces the timeline clip.

## 5. Next Concrete Action

* Produce and review the 12-shot opening pilot through Production Studio: Flow for SHOT_01-02, Remotion infographic/still-motion for SHOT_03-06 and SHOT_10-12, and Remotion 2.5D character B-roll for SHOT_07-09.
