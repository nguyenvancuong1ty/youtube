#!/usr/bin/env python3
"""Render the Vietnamese 30-second Bessemer visual prototype with local FFmpeg."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"


def duration_seconds(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


def main():
    audio = PROJECT / "narration_vi_30s.mp3"
    output = PROJECT / "shot_001_vi_test_v2.mp4"
    if output.exists():
        sys.exit("Refusing to overwrite existing output: {}".format(output))
    if not audio.exists():
        sys.exit("Missing audio: {}".format(audio))

    total = duration_seconds(audio)
    segment_a = 10.2
    segment_b = 10.5
    transition = 0.5
    segment_c = total - segment_a - segment_b
    if segment_c <= 1:
        sys.exit("Audio is too short for the prototype timing.")

    visual_a = ROOT / "visual_tests" / "flux_klein_bessemer_keyframe_001.png"
    visual_b = PROJECT / "visual_02_converter_cutaway.png"
    visual_c = PROJECT / "visual_03_steel_world.png"
    captions = PROJECT / "captions_vi.srt"
    for path in (visual_a, visual_b, visual_c, captions):
        if not path.exists():
            sys.exit("Missing input: {}".format(path))

    def clip_filter(index, seconds, zoom):
        return (
            "[{}:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            "crop=1920:1080,zoompan=z='min(zoom+{},1.10)':d=1:s=1920x1080:fps=30,"
            "trim=duration={},fade=t=in:st=0:d={},fade=t=out:st={}:d={},setpts=PTS-STARTPTS[v{}]"
        ).format(index, zoom, seconds, transition, max(0, seconds - transition), transition, index)

    captions_path = str(captions).replace("\\", "\\\\").replace(":", "\\:")
    filters = ";".join([
        clip_filter(0, segment_a, "0.00028"),
        clip_filter(1, segment_b, "0.00035"),
        clip_filter(2, segment_c, "0.00022"),
        "[v0][v1][v2]concat=n=3:v=1:a=0[vbase]",
        "[vbase]subtitles={}:force_style='FontName=DejaVu Sans,FontSize=30,PrimaryColour=&H00FFFFFF,OutlineColour=&HAA000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=62'[vout]".format(captions_path),
    ])
    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-n",
        "-loop", "1", "-framerate", "30", "-t", str(segment_a), "-i", str(visual_a),
        "-loop", "1", "-framerate", "30", "-t", str(segment_b), "-i", str(visual_b),
        "-loop", "1", "-framerate", "30", "-t", str(segment_c), "-i", str(visual_c),
        "-i", str(audio),
        "-filter_complex", filters,
        "-map", "[vout]", "-map", "3:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print("Wrote {} ({:.2f} seconds)".format(output, total))


if __name__ == "__main__":
    main()
