# Project Production State: Volcano friend VI

**Directory**: `restart-market-research/production/volcano_friend_vi/`  
**Last Updated**: 2026-08-08  
**Current Stage**: Stage 4 Complete -> Ready for Stage 5 (Reference Asset Pack & Prompting)

---

## 1. Master Candidate Selection

| Asset Type | Selected File | Metrics / Settings | SHA-256 Checksum | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Master Script** | `narration_vi_v1_cot.txt` | 1618 words | `88403e8a7750...` | `MASTER` |
| **Master Voice** | `narration_vi_v1_cot_narration.mp3` | 341.35s, Mono 48kHz | `6add48905994c682c436928b4b4a1516a35e70f7b4e44a6a7368571744c59d76` | `MASTER` |
| **Master Mix (BGM)** | `narration_vi_v1_cot_with_music_15pct.mp3` | Voice 100% + BGM 15% | `299033dababa7f9ba02014bd546905d9d2bf3caf7e20ddb42a0961ffe25b2537` | `MASTER` |

---

## 2. Stage 3: Timeline & Subtitle Assets

* **Timeline Transcription JSON**: `timeline_transcript_vi.json` (57 discrete sentences, 341.35s).
* **Standard Subtitle SRT**: `captions_vi.srt`.

---

## 3. Stage 4: Shot Breakdown Manifests

* **Machine-Readable Source of Truth**: `shot_plan_stage4_rich.json` (57 shots, ~5.99s/shot).
* **Human-Readable Preview Dashboard**: `shot_plan_stage4.md`.

---

## 4. Next Concrete Action (Stage 5)

* Generate the fixed reference pack (characters, models, color palette).
* Freeze visual art style rules before generating individual shot prompts.
