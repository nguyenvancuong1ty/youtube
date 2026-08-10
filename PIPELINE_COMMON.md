# Common Video Production Pipeline (Engine-Agnostic 3D Architecture)

Last updated: 2026-08-09

This is the reusable workflow for every video project in this workspace.

---

## 🏗️ Core Architecture Diagram

```text
                    SCRIPT ✅
                       │
                       ▼
                    TTS MP3 ✅
                       │
                       ▼
                Timeline / Alignment
                       │
                       ▼
                 AI STORYBOARD
                       │
                       ▼
              ┌──────────────────┐
              │   SCENE DSL      │
              │   JSON × N       │
              │                  │
              │ Engine-agnostic  │
              └────────┬─────────┘
                       │
                    BullMQ
                       │
              ┌────────┴────────┐
              ▼                 ▼
       Unity Renderer      Blender Renderer
          C# MVP               Python
              │                 │
              └────────┬────────┘
                       ▼
                    Shot MP4
                       │
                       ▼
                     FFmpeg
                       │
                       ▼
                  FINAL VIDEO
```

---

## 🎯 10 Nguyên tắc Vận hành Cốt lõi

1. **Unity là renderer đầu tiên**: Tận dụng realtime rendering tốc độ cao và hệ sinh thái 3D asset phong phú.
2. **Blender là backend dự phòng/mở rộng**: Kiến trúc sẵn sàng nhận cùng Scene DSL JSON, mở rộng sau MVP.
3. **Scene DSL là trung tâm**: Định dạng JSON đặc tả cảnh quay hoàn toàn độc lập engine (Engine-agnostic).
4. **Codex viết Renderer chung**: Viết engine core để diễn dịch Scene DSL tự động, không viết renderer riêng lẻ cho từng video.
5. **Asset Free trước**: Tận dụng triệt để thư viện asset 3D miễn phí; chỉ mua hoặc AI generate khi thư viện thiếu.
6. **1 Shot = 1 JSON = 1 Job = 1 MP4**: Mỗi shot phân cảnh là một đơn vị độc lập, dễ dàng phân tán và render song song.
7. **BullMQ điều phối hàng đợi**: Quản lý job queue, retry, phân phối render task cho các workers.
8. **Render GPU RTX 5060 Ti 16GB**: Tối ưu hóa render trên phần cứng GPU cục bộ (ban đầu benchmark 1 worker / GPU).
9. **FFmpeg đóng vai trò Muxer/Assembler**: Ghép nối các Shot MP4 + Master Audio + Subtitles SRT + Transitions thành Master Video cuối cùng.
10. **AI đóng vai trò "Đạo diễn"**: Phân tích kịch bản, storyboard, bố cục góc máy, gán asset, nhịp điệu (timing) và animation cue. Engine 3D chịu trách nhiệm thực thi đồ họa chính xác.

---

## 🔄 Quy trình Sản xuất 7 Giai đoạn (The 7-Stage Flow)

| Giai đoạn | Tên Giai đoạn | Vai trò & Tiêu chuẩn Đầu ra (Deliverables) |
| :---: | :--- | :--- |
| **Stage 1** | **Scriptwriting** | Kịch bản giọng đọc chuẩn, cấu trúc hook, logic nhân quả, khoa học fact-checked. (`narration_vi_v<ver>_cot.txt`) |
| **Stage 2** | **Audio Master Mix** | Giọng đọc TTS (Mono 48 kHz) + Nhạc nền BGM (15% volume, 4s outro fade). (`narration_..._with_music_15pct.mp3`) |
| **Stage 3** | **Timeline & Alignment** | Mốc thời gian chính xác từng câu thoại (`timeline_transcript_vi.json`) và phụ đề chuẩn (`captions_vi.srt`). |
| **Stage 4** | **AI Storyboard** | AI phân tích kịch bản & timeline để tạo storyboard đạo diễn: bối cảnh, camera trajectory, nhân vật, hành động, visual cue. |
| **Stage 5** | **Scene DSL Generator** | Xuất bộ JSON độc lập engine cho từng shot (`shot_01.scene.json`, `shot_02.scene.json`...). |
| **Stage 6** | **3D Engine Rendering (BullMQ + Unity/Blender)** | Hàng đợi BullMQ phân phối job cho Unity C# Renderer (hoặc Blender Python) render ra từng clip (`shot_01.mp4`, `shot_02.mp4`...). |
| **Stage 7** | **FFmpeg Final Assembly** | Ghép chuỗi clip MP4 + Master Audio Mix + Subtitle SRT + Transitions thành video xuất bản cuối cùng (`final_assembled_video.mp4`). |

---

## 🚀 Kế hoạch Triển khai MVP (Vertical Slice)

Mục tiêu: Xây dựng và kiểm chứng thông suốt luồng từ đầu đến cuối với quy mô nhỏ (3 shot):

```text
1 Master MP3
     ↓
  Timeline
     ↓
3 Scene JSON
     ↓
Unity C# Renderer
     ↓
 3 Shot MP4
     ↓
FFmpeg Stitcher
     ↓
30–60s Final Video
```

### Lộ trình Mở rộng (Post-MVP)
1. **Giai đoạn 1**: Kiểm chứng 3 shot Vertical Slice thành công ➔ Mở rộng lên 10 shot ➔ 50 shot.
2. **Giai đoạn 2**: Bổ sung Thư viện Nhân vật + Lip-sync + Animation Library + Asset Resolver tự động.
3. **Giai đoạn 3**: Kích hoạt Backend Blender Renderer (Python) cho các cảnh cần hiệu ứng vật lý / ray-tracing nâng cao.
