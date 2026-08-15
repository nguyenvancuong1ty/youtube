import asyncio
import edge_tts
from pathlib import Path

# Supported Vietnamese Neural voices
VOICES = {
    "nam": "vi-VN-NamMinhNeural",   # Male voice
    "nu": "vi-VN-HoaiMyNeural",     # Female voice
}


async def _tts_async(text: str, output_path: Path, voice_key: str, rate: str, pitch: str):
    voice = VOICES.get(voice_key, VOICES["nam"])
    print(f"Đang chuyển văn bản sang giọng nói bằng Edge-TTS...")
    print(f"Giọng đọc: {voice} (Tốc độ: {rate}, Độ cao: {pitch})")

    kwargs = {}
    if rate and rate not in ("+0%", "0%"):
        kwargs["rate"] = rate
    if pitch and pitch not in ("+0Hz", "0Hz"):
        kwargs["pitch"] = pitch

    communicate = edge_tts.Communicate(text, voice, **kwargs)
    await communicate.save(str(output_path))
    print(f"✅ File âm thanh đã được lưu tại: {output_path}")


def generate_voice(
    script_path: Path,
    output_path: Path,
    voice_key: str = "nam",
    rate: str = "+0%",
    pitch: str = "+0Hz",
):
    with open(script_path, "r", encoding="utf-8") as f:
        text = f.read().strip()

    if not text:
        raise ValueError(f"File kịch bản tại {script_path} trống!")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_tts_async(text, output_path, voice_key, rate, pitch))
