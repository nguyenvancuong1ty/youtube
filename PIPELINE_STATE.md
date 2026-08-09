# Workspace Production State & Project Registry

Last updated: 2026-08-08

This file is the root index of all production projects in the workspace.
Each individual project maintains its own self-contained `STATE.md`, `shot_plan_stage4_rich.json`, and assets in its production folder.

---

## Active Projects Index

| Project Name | Production Directory | Current Stage | Master Audio Status | Project State File |
| :--- | :--- | :--- | :--- | :--- |
| **Ocean friend VI** | `restart-market-research/production/ocean_friend_vi/` | **Stage 6 Planned** (hybrid graph, 54 shots) | `narration_vi_v2_cot_with_music_15pct.mp3` (MASTER) | [STATE.md](file:///home/cuongdev/Documents/Youtube/restart-market-research/production/ocean_friend_vi/STATE.md) |
| **Volcano friend VI** | `restart-market-research/production/volcano_friend_vi/` | **Stage 4 Complete** (57 shots) | `narration_vi_v1_cot_with_music_15pct.mp3` (MASTER) | [STATE.md](file:///home/cuongdev/Documents/Youtube/restart-market-research/production/volcano_friend_vi/STATE.md) |
| **Prehistoric friend VI** | `restart-market-research/production/prehistoric_friend_vi/` | Stage 2 TTS Candidates | `v3_cot_narration.mp3` (Review QC) | [STATE.md](file:///home/cuongdev/Documents/Youtube/restart-market-research/production/prehistoric_friend_vi/STATE.md) |
| **Bessemer long VI** | `restart-market-research/production/bessemer_long_vi/` | Stage 2 TTS Candidates | `v3_friend.mp3` (Review QC) | [STATE.md](file:///home/cuongdev/Documents/Youtube/restart-market-research/production/bessemer_long_vi/STATE.md) |
| **Quetzalcoatlus VI** | `restart-market-research/production/quetzalcoatlus_vi/` | Stage 2 TTS Candidates | `controversy_v2_narration.mp3` (Review QC) | [STATE.md](file:///home/cuongdev/Documents/Youtube/restart-market-research/production/quetzalcoatlus_vi/STATE.md) |

---

## Architecture Rules

1. **Per-Project Isolation**: Every project must contain its own `STATE.md`, `timeline_transcript_vi.json`, `captions_vi.srt`, `shot_plan_stage4_rich.json`, and `shot_plan_stage4.md`.
2. **Root File Scope**: This root `PIPELINE_STATE.md` serves strictly as the global registry and status dashboard.
3. **Stage Automation**: Use `python3 restart-market-research/create_production_package.py` to auto-initialize new project folders and their dedicated `STATE.md`.
