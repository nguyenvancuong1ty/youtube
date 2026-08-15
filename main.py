"""
YouTube Pipeline CLI
Sinh kịch bản + Tạo giọng nói tự động
"""
import argparse
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env
load_dotenv()

from pipeline.script.generator import generate_script
from pipeline.voice.generator import generate_voice


def main():
    parser = argparse.ArgumentParser(
        description="🎬 YouTube Pipeline: Sinh kịch bản + Tạo giọng nói tự động.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ sử dụng:
  python main.py script --prompt "Câu chuyện về Trần Quốc Tuấn"
  python main.py voice --input output/script.txt
  python main.py full --prompt "Câu chuyện về Trần Quốc Tuấn" --style dramatic --voice nam
        """,
    )

    subparsers = parser.add_subparsers(dest="command", required=True, help="Lệnh")

    # --- Command: script ---
    sp = subparsers.add_parser("script", help="Sinh kịch bản từ chủ đề")
    sp.add_argument("--prompt", required=True, help="Chủ đề / ý tưởng kịch bản")
    sp.add_argument("--output", default="output/script.txt", help="File lưu kịch bản (.txt)")
    sp.add_argument(
        "--style",
        default="dramatic",
        choices=["dramatic", "educational", "funny", "storytelling"],
        help="Phong cách kể chuyện",
    )

    # --- Command: voice ---
    vp = subparsers.add_parser("voice", help="Chuyển kịch bản chữ thành giọng đọc")
    vp.add_argument("--input", required=True, help="File kịch bản đầu vào (.txt)")
    vp.add_argument("--output", default="output/voice.mp3", help="File âm thanh đầu ra (.mp3)")
    vp.add_argument("--voice", default="nam", choices=["nam", "nu"], help="Giọng đọc")
    vp.add_argument("--rate", default="+0%", help="Tốc độ nói (vd: +10%%, -5%%)")
    vp.add_argument("--pitch", default="+0Hz", help="Độ cao giọng (vd: +2Hz, -1Hz)")

    # --- Command: full ---
    fp = subparsers.add_parser("full", help="Toàn bộ pipeline: kịch bản → giọng nói")
    fp.add_argument("--prompt", required=True, help="Chủ đề / ý tưởng kịch bản")
    fp.add_argument("--output-dir", default="output", help="Thư mục lưu kết quả")
    fp.add_argument("--style", default="dramatic", help="Phong cách kịch bản")
    fp.add_argument("--voice", default="nam", choices=["nam", "nu"], help="Giọng đọc")
    fp.add_argument("--rate", default="+0%", help="Tốc độ nói")
    fp.add_argument("--pitch", default="+0Hz", help="Độ cao giọng")

    args = parser.parse_args()

    if args.command == "script":
        output_path = Path(args.output)
        generate_script(args.prompt, output_path, args.style)

    elif args.command == "voice":
        generate_voice(Path(args.input), Path(args.output), args.voice, args.rate, args.pitch)

    elif args.command == "full":
        out_dir = Path(args.output_dir)
        script_path = out_dir / "script.txt"
        voice_path = out_dir / "voice.mp3"

        print("━" * 50)
        print("📝 Bước 1/2: Sinh kịch bản...")
        print("━" * 50)
        generate_script(args.prompt, script_path, args.style)

        print("\n" + "━" * 50)
        print("🎙️  Bước 2/2: Tạo giọng nói...")
        print("━" * 50)
        generate_voice(script_path, voice_path, args.voice, args.rate, args.pitch)

        print(f"\n✅ Hoàn tất! Kết quả lưu tại: {out_dir.resolve()}/")
        print(f"   📄 Kịch bản : {script_path}")
        print(f"   🔊 Giọng nói: {voice_path}")


if __name__ == "__main__":
    main()
