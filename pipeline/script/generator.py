import json
import os
import urllib.request
from pathlib import Path

# Load from env (fallback to hardcoded for backward compat)
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY", "")
MODEL = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash")

SYSTEM_PROMPT = """Bạn là một biên kịch chuyên nghiệp chuyên viết kịch bản lời thoại (narration script) cho kênh YouTube kể chuyện bằng tiếng Việt.
Phong cách viết kịch bản của bạn:
- Cuốn hút, kịch tính, lôi cuốn người nghe ngay từ những giây đầu tiên.
- Câu cú ngắn gọn, nhịp điệu kể chuyện dồn dập hoặc trầm ấm tùy thuộc vào ngữ cảnh.
- Tránh dùng các từ ngữ quá sáo rỗng hoặc học thuật. Tập trung vào kể câu chuyện thực tế, sinh động.
- Lời thoại phải tự nhiên để khi chuyển sang giọng nói AI (TTS) nghe mượt mà như người thật đang tâm sự hoặc kể lại câu chuyện của họ.

Hãy viết một kịch bản hoàn chỉnh (chỉ bao gồm lời thoại người nói, không chứa mô tả hình ảnh, không chứa nhãn phân cảnh, không chứa tên nhân vật nói đầu dòng, chỉ có nội dung văn bản thuần túy để đọc thành tiếng)."""


def generate_script(prompt: str, output_path: Path, style: str = "dramatic") -> str:
    if not OPENROUTER_KEY:
        raise EnvironmentError("OPENROUTER_KEY chưa được thiết lập trong file .env")

    print(f"Đang sinh kịch bản với chủ đề: '{prompt}' (phong cách: {style})...")

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json",
    }

    user_prompt = f"Hãy viết kịch bản kể chuyện tiếng Việt theo phong cách '{style}' về chủ đề sau:\n{prompt}"

    data = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }

    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            res = json.loads(resp.read().decode())
            script_text = res["choices"][0]["message"]["content"].strip()

            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(script_text)

            print(f"✅ Kịch bản đã được lưu tại: {output_path}")
            return script_text
    except Exception as e:
        print("❌ Lỗi khi gọi API sinh kịch bản:", e)
        raise e
