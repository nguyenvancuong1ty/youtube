# Workspace Production State and Project Registry

Last updated: 2026-08-12

The workspace is transitioning to the Blender-centric production architecture defined in `pipeline_3d/newpl.txt`. Audio generation and alignment remain separate, completed inputs to video production.

## Active Projects

| Project | Production directory | Current stage | Master audio status | Next action |
| :--- | :--- | :--- | :--- | :--- |
| Ocean friend VI | `restart-market-research/production/ocean_friend_vi/` | Stage 3 ready: timeline and audio locked | `narration_vi_v2_cot_with_music_15pct.mp3` | Create a three-shot `timeline.json` for the Blender Phase 1 vertical slice |
| Volcano friend VI | `restart-market-research/production/volcano_friend_vi/` | Stage 3 ready: timeline and audio locked | `narration_vi_v1_cot_with_music_15pct.mp3` | Queue after Ocean Friend Phase 1 succeeds |
| Prehistoric friend VI | `restart-market-research/production/prehistoric_friend_vi/` | Stage 2: TTS candidates | Review QC | Approve the master audio and BGM |
| Bessemer long VI | `restart-market-research/production/bessemer_long_vi/` | Stage 2: TTS candidates | Review QC | Approve the master audio and BGM |
| Quetzalcoatlus VI | `restart-market-research/production/quetzalcoatlus_vi/` | Stage 2: TTS candidates | Review QC | Approve the master audio and BGM |

## Immediate Target: Blender Phase 1 Vertical Slice

```text
Ocean Friend master MP3
  |
  v
Locked timeline and subtitles
  |
  v
Three-shot timeline.json
  |
  v
Blender CLI scene build and EEVEE render
  |
  v
Three shot MP4 files
  |
  v
FFmpeg assembly with audio and subtitles
  |
  v
30-60 second proof-of-concept video
```

The old Unity renderer, semantic Scene DSL, BullMQ queue, and prototype assets were removed from `pipeline_3d` on 2026-08-12. MCP remains a development/debugging aid only and is not part of production execution.
