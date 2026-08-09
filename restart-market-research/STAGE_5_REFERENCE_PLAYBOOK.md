# HƯỚNG DẪN ĐÓNG GÓI CHUẨN STAGE 5: REFERENCE ASSET PACK & ART DIRECTION

Tài liệu này là **Playbook quy chuẩn tái sử dụng 100% cho mọi dự án video** (như *Núi lửa, Sa mạc, Rừng Amazon, Sao Hỏa, Băng đầm...*) để thiết lập bộ hình ảnh mốc (Anchor Assets) và phong cách đồ họa trước khi bước vào Stage 6.

---

## 🎯 1. NGUYÊN TẮC VÀNG VỀ PHONG CÁCH (ART STYLE PRINCIPLE)

* **Tuyệt đối không dùng người thật (No Photorealistic Humans)**: Tránh 100% các vi phạm chính sách của Meta/YouTube về Deepfake, AI Impersonation, bản quyền khuôn mặt và nội dung bạo lực ghê rợn.
* **Chuẩn hóa 3D Stylized Vinyl Figurine**:
  * Mô hình 3D đất nặn/nhựa vinyl kiểu hoạt hình Pixar / Illumination.
  * Nhân vật biểu cảm hài hước, tỷ lệ đầu to hơi chibi (châm biếm pop-sci).
  * Giữ vững tính nhất quán nhân vật (Character Consistency) qua 50+ shots mà không bị méo mặt.

---

## 📐 2. BỘ 3 ANCHOR BẮT BUỘC CHO MỌI DỰ ÁN (THE 3-ANCHOR RULE)

Mỗi dự án trước khi gen video đều phải khóa 3 file ảnh mốc trong thư mục `production/<tên_dự_án>/assets/`:

| Loại Anchor | Tên file mốc | Mục đích | Ví dụ cho dự án "Núi lửa" |
| :--- | :--- | :--- | :--- |
| **Anchor 1: Nhân vật chính** | `character_friend_anchor.jpg` | Khóa nhận diện "thằng cốt" (tóc, kính, biểu cảm, trang phục). | Thằng cốt mặc đồ bảo hộ nhiệt màu cam, kính tròn. |
| **Anchor 2: Mối nguy / Thực thể** | `threat_entity_anchor.jpg` | Khóa hình ảnh hiểm họa sinh học hoặc vật lý. | Dòng nham thạch & khí độc Pyroclastic Flow 3D. |
| **Anchor 3: Môi trường cực hạn** | `environment_anchor.jpg` | Khóa bối cảnh không gian và ánh sáng. | Miệng núi lửa đang sôi trào với khói lưu huỳnh. |

---

## 🎨 3. BẢNG MÀU CHUẨN (THE 5-COLOR SYSTEM)

Mỗi dự án phải định nghĩa rõ 5 mã màu hex:
1. **Background Primary (Nền chính)**: Màu chủ đạo của môi trường (vd: Xanh thẳm `#040d1a` cho đại dương, Đỏ nham thạch `#2b0b00` cho núi lửa).
2. **Surface / Midtone (Trung gian)**: Mặt nước / Vách đá / Nền đất.
3. **Character Accent (Điểm nhấn nhân vật)**: Màu áo / Phao / Trang phục (`#ff6b35` hoặc `#ffc107`).
4. **Scientific HUD (Đồ họa khoa học)**: Cyan Bioluminescence (`#00f5d4`) cho các đường radar, nhịp tim, số liệu.
5. **Critical Alert (Cảnh báo sinh tử)**: Bio Crimson (`#ff0054`) cho đồng hồ đếm ngược, thanh đo nguy hiểm.

---

## 💻 4. CÔNG THỨC PROMPT CHUẨN ĐỂ GEN TỪNG SHOT Ở STAGE 6

```text
[SUBJECT ANCHOR] + [SPECIFIC ACTION TỪ SHOT JSON] + [CAMERA MOTION & FRAMING] + [STYLE & LIGHTING RULES]
```
