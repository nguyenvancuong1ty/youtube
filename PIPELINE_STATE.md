# Workspace Production State & Project Registry

Last updated: 2026-08-09

This file is the root index of all production projects in the workspace, operating under the **Engine-Agnostic 3D Rendering Architecture (Scene DSL + Unity/Blender)**.

---

## 🎯 Active Projects Index

| Project Name | Production Directory | Current Stage | Master Audio Status | Next Action |
| :--- | :--- | :--- | :--- | :--- |
| **Ocean friend VI** | `restart-market-research/production/ocean_friend_vi/` | **Stage 3 Ready** (Timeline & Audio locked) | `narration_vi_v2_cot_with_music_15pct.mp3` (MASTER) | Chuyển sang tạo 3 Scene DSL JSON cho MVP Unity Vertical Slice |
| **Volcano friend VI** | `restart-market-research/production/volcano_friend_vi/` | **Stage 3 Ready** (Timeline & Audio locked) | `narration_vi_v1_cot_with_music_15pct.mp3` (MASTER) | Hàng chờ sau khi hoàn tất MVP Ocean Friend |
| **Prehistoric friend VI** | `restart-market-research/production/prehistoric_friend_vi/` | Stage 2 TTS Candidates | `v3_cot_narration.mp3` (Review QC) | Duyệt Master Audio & BGM |
| **Bessemer long VI** | `restart-market-research/production/bessemer_long_vi/` | Stage 2 TTS Candidates | `v3_friend.mp3` (Review QC) | Duyệt Master Audio & BGM |
| **Quetzalcoatlus VI** | `restart-market-research/production/quetzalcoatlus_vi/` | Stage 2 TTS Candidates | `controversy_v2_narration.mp3` (Review QC) | Duyệt Master Audio & BGM |

---

## 🚀 Immediate Target: Unity MVP Vertical Slice

```text
1 Master MP3 (Ocean Friend VI)
     ↓
Timeline (Stage 3)
     ↓
3 Scene DSL JSON (Shots 01, 02, 03)
     ↓
Unity C# Renderer (Realtime GPU RTX 5060 Ti)
     ↓
3 Shot MP4
     ↓
FFmpeg Stitcher (Audio + Subtitles + Transitions)
     ↓
30–60s Proof-of-Concept Video
```
