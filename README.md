# YouTube Script & Voice Pipeline

Pipeline tự động sinh kịch bản và tạo giọng nói cho kênh YouTube tiếng Việt.

## Cấu trúc

```
.
├── main.py                    # Entry point CLI
├── pipeline/
│   ├── script/
│   │   └── generator.py       # Sinh kịch bản (OpenRouter / Gemini)
│   └── voice/
│       └── generator.py       # Tạo giọng nói (Edge-TTS)
├── output/                    # Kết quả đầu ra (script.txt, voice.mp3)
├── .env                       # API keys
└── pyproject.toml
```

## Cài đặt

```bash
pip install edge-tts python-dotenv
```

## Cấu hình `.env`

```env
OPENROUTER_KEY=sk-or-v1-...
OPENROUTER_MODEL=google/gemini-2.5-flash   # tùy chọn
```

## Sử dụng

### Sinh kịch bản
```bash
python main.py script --prompt "Câu chuyện về Trần Quốc Tuấn" --style dramatic
```

### Tạo giọng nói từ kịch bản có sẵn
```bash
python main.py voice --input output/script.txt --voice nam
```

### Toàn bộ pipeline (kịch bản → giọng nói)
```bash
python main.py full --prompt "Câu chuyện về Trần Quốc Tuấn" --style dramatic --voice nu
```

## Tùy chọn

| Tham số | Giá trị | Mô tả |
|---------|---------|-------|
| `--style` | `dramatic`, `educational`, `funny`, `storytelling` | Phong cách kịch bản |
| `--voice` | `nam`, `nu` | Giọng đọc nam / nữ |
| `--rate` | `+10%`, `-5%` | Tốc độ đọc |
| `--pitch` | `+2Hz`, `-1Hz` | Độ cao giọng |
