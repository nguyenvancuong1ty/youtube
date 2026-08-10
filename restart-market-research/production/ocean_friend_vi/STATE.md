# Project Production State: Ocean Friend VI

**Directory**: `restart-market-research/production/ocean_friend_vi/`  
**Last Updated**: 2026-08-09  
**Current Stage**: Stage 3 Ready -> Chuẩn bị cho MVP Unity Scene DSL (3 Shot Vertical Slice)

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

## 3. Next Action: Unity 3D Scene DSL MVP (3 Shots)

* **Shot 01 (0.0s – 3.8s)**: Khởi đầu trôi dạt tại Point Nemo -> Tạo `shot_01.scene.json`
* **Shot 02 (3.8s – 8.1s)**: Bối cảnh bản đồ / Tọa độ cô lập -> Tạo `shot_02.scene.json`
* **Shot 03 (8.1s – 12.3s)**: Tỷ lệ không gian trạm ISS -> Tạo `shot_03.scene.json`
* Render qua Unity C# Renderer -> Xuất 3 clip MP4 -> Ghép qua FFmpeg với audio & subtitle.
