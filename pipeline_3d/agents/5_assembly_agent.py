#!/usr/bin/env python3
"""
Agent 5: FFmpeg Assembly & Muxing Agent
Stitches rendered 3D Shot MP4s with Master Audio and Subtitles into the final deliverable video.
"""
import sys
import subprocess
import argparse
from pathlib import Path


def assemble_final_video(
    clips_dir: Path,
    audio_file: Path,
    srt_file: Path,
    output_file: Path
) -> Path:
    """Concatenate video clips and mux with audio & subtitles."""
    clips = sorted(list(clips_dir.glob("*.mp4")), key=lambda p: p.stem)
    if not clips:
        raise FileNotFoundError(f"No MP4 clips found in {clips_dir}!")
    if not audio_file.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_file}")
    if not srt_file.exists():
        raise FileNotFoundError(f"Subtitle file not found: {srt_file}")

    print(f"🎞️ [Agent 5: Assembly] Found {len(clips)} clip(s) to assemble:")
    for c in clips:
        print(f"   - {c.name}")

    output_file.parent.mkdir(parents=True, exist_ok=True)
    concat_list_file = output_file.parent / "concat_list.txt"

    # Write concat list
    with open(concat_list_file, "w", encoding="utf-8") as f:
        for c in clips:
            f.write(f"file '{c.resolve()}'\n")

    print(f"⚙️ [Agent 5] Muxing video with Master Audio ({audio_file.name}) and Subtitles ({srt_file.name})...")

    # FFmpeg command: concatenate video, trim the audio naturally to the clip
    # duration, and burn the supplied captions. The three-shot MVP must not
    # retain the remaining narration after its final rendered frame.
    subtitle_path = str(srt_file.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list_file),
        "-i", str(audio_file),
        "-vf", f"subtitles='{subtitle_path}'",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(output_file)
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg assembly failed:\n{res.stderr}")

    print(f"🎉 [Agent 5: Assembly] Successfully exported Master Video:")
    print(f"   👉 Output: {output_file.resolve()}")
    print(f"   👉 Size: {output_file.stat().st_size / (1024*1024):.2f} MB")

    return output_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 5: FFmpeg Assembly Agent")
    parser.add_argument("--clips-dir", type=str, required=True, help="Directory containing rendered shot MP4s")
    parser.add_argument("--audio", type=str, required=True, help="Path to Master Audio Mix MP3")
    parser.add_argument("--captions", type=str, required=True, help="Path to captions_vi.srt")
    parser.add_argument("--output", type=str, default="final_video.mp4", help="Path to output MP4")
    args = parser.parse_args()

    assemble_final_video(
        Path(args.clips_dir),
        Path(args.audio),
        Path(args.captions),
        Path(args.output)
    )
