# KHUNG TIÊU CHUẨN ĐÓNG GÓI KỊCH BẢN & VOICE (FRAMEWORK STEP 1 & STEP 2)

Tài liệu này đóng gói toàn bộ công thức chuẩn hóa để sản xuất hàng loạt các kịch bản video dạng **Pop-Sci / Edutainment / Sinh tồn giả định (Cực hạn sinh học)** cho định dạng YouTube Video / Facebook In-Stream.

---

## 🎯 STEP 1: CÔNG THỨC THIẾT KẾ KỊCH BẢN (5 CHẶNG BẮT BUỘC)

Mọi kịch bản đều tuân theo cấu trúc giữ chân người xem (Viewer Retention) với nhịp độ 3 – 5 phút (~900 – 1.300 từ):

| Chặng | Tên giai đoạn | Thời lượng | Kỹ thuật cốt lõi (Formula) |
| :--- | :--- | :--- | :--- |
| **01** | **The Absurd Hook** | `00:00 - 00:30` | Đặt giả thuyết sốc với "thằng cốt" + Nghịch lý địa lý/vật lý ngay 3 giây đầu. |
| **02** | **Cú sốc đầu tiên (0 – 1h)** | `00:30 - 01:15` | Đánh gục ảo tưởng của con người bằng một định luật vật lý/sinh lý cơ bản. |
| **03** | **Bi kịch hóa sinh (12h)** | `01:15 - 02:15` | Hiện tượng phản tác dụng sinh học (uống nước biển, hạ đường huyết, ảo giác não). |
| **04** | **Kẻ săn mồi / Môi trường cực đoan (24h)** | `02:15 - 03:15` | "Sa mạc sinh học", hiện tượng thiên nhiên kỳ lạ hoặc sinh vật đặc thù xuất hiện. |
| **05** | **Sự sụp đổ & Triết lý tiến hóa (48h - 72h)** | `03:15 - 04:00` | Bài học "sự đánh đổi của tiến hóa" + Outro kêu gọi tương tác (CTA) thách thức người xem. |

---

## 🎙️ STEP 2: QUY TRÌNH THU ÂM & MIX ÂM THANH TỰ ĐỘNG

Quy trình kỹ thuật gồm 3 bước chuẩn hóa:
1. **Kiểm duyệt văn bản (Text Cleansing)**:
   - Đồng bộ 100% danh xưng: `thằng cốt` / `thằng cốt của bạn`.
   - Ngắt câu bằng dấu chấm câu rõ ràng để TTS ngắt nghỉ tự nhiên.
2. **Render TTS continuous narration**:
   - Sử dụng giọng `Nhỏ Ngọt Ngào` (`voice-index 0`, endpoint `/api/tts/narration`).
   - Chuẩn hóa âm thanh đầu ra: `Mono 48.000 Hz, 192 kbps MP3`.
3. **Audio Master Mix**:
   - Voice: 100% (`volume=1.0`).
   - Nhạc nền (BGM): 15% (`volume=0.15`) với hiệu ứng `afade` 4 giây cuối.
