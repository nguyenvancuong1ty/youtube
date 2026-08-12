# Project Production State: Ocean Friend VI

**Directory**: `restart-market-research/production/ocean_friend_vi/`
**Last Updated**: 2026-08-12
**Current Stage**: Stage 3 ready. The timeline is available in this checkout; the approved master MP3 must be transferred to the render machine before final assembly. The project is the input for the Blender Phase 1 three-shot vertical slice.

## 1. Master Candidate Selection

| Asset type | Selected file | Metrics / settings | SHA-256 checksum | Status |
| :--- | :--- | :--- | :--- | :--- |
| Master script | `narration_vi_v2_cot.txt` | 948 words | `88e7b99c824c...` | `MASTER` |
| Master voice | `narration_vi_v2_cot_narration.mp3` | 224.112 s, mono, 48 kHz, 192k MP3 | `f09dffd0fe8e809089078f589b25340dd1a0f973077d32a4316d8e039aa00b05` | `MASTER` |
| Master mix | `narration_vi_v2_cot_with_music_15pct.mp3` | Voice 100% plus BGM 15%; 224.136 s | `2ef86d428b67204a0e32b7fc279a5ba35748c2ee71b472505a0caf5b0c903605` | `MASTER` |

## 2. Stage 3: Timeline and Subtitle Assets

- Timeline: `timeline_transcript_vi.json`, 224.11 seconds and 54 sentence boundaries.
- Word alignment: `timeline_transcript_vi_words.json` and `whisper_vi_words.json`.
- Caption export and burn-in are deferred until the final assembly phase; no SRT is present in this checkout.

## 3. Next Action: Blender Phase 1 Vertical Slice

- Create a hand-authored `timeline.json` for three opening shots, retaining the current timing boundaries: 0.0-3.8 s, 3.8-8.1 s, and 8.1-12.3 s.
- Use placeholder assets and procedural Blender environments to validate scene construction, camera presets, EEVEE render, and per-shot MP4 output.
- Copy the locked master mix to this project directory on the render machine, then assemble the three approved clips via FFmpeg.

No Unity renderer, BullMQ queue, or MCP call is part of the production run. MCP may be used only while developing or inspecting Blender scenes.
