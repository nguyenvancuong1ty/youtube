#!/usr/bin/env python3
"""Render v3 of the 30-second Bessemer test with 2.5D B-roll layers.

This is deliberately a compositing prototype: Flux generates only reusable
illustrative cut-outs, while labels and animated process marks are rendered
deterministically in FFmpeg.
"""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"


def duration_seconds(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


def main() -> None:
    audio = PROJECT / "narration_vi_30s.mp3"
    output = PROJECT / "shot_001_vi_broll_v3.mp4"
    visual_a = ROOT / "visual_tests" / "flux_klein_bessemer_keyframe_001.png"
    visual_b = PROJECT / "visual_02_converter_cutaway.png"
    visual_c = PROJECT / "visual_03_steel_world.png"
    converter = PROJECT / "assets" / "converter_layer.png"
    workers = PROJECT / "assets" / "workers_layer.png"
    captions = PROJECT / "captions_vi.srt"
    required = (audio, visual_a, visual_b, visual_c, converter, workers, captions)

    if output.exists():
        sys.exit(f"Refusing to overwrite existing output: {output}")
    for path in required:
        if not path.exists():
            sys.exit(f"Missing input: {path}")

    total = duration_seconds(audio)
    segment_a, segment_b, transition = 10.2, 10.5, 0.5
    segment_c = total - segment_a - segment_b
    if segment_c <= 1:
        sys.exit("Audio is too short for the prototype timing.")

    def clip_filter(index: int, seconds: float, zoom: str) -> str:
        return (
            f"[{index}:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,zoompan=z='min(zoom+{zoom},1.10)':d=1:s=1920x1080:fps=30,"
            f"trim=duration={seconds},fade=t=in:st=0:d={transition},"
            f"fade=t=out:st={max(0, seconds-transition)}:d={transition},setpts=PTS-STARTPTS[v{index}]"
        )

    captions_path = str(captions).replace("\\", "\\\\").replace(":", "\\:")
    filters = ";".join([
        clip_filter(0, segment_a, "0.00028"),
        clip_filter(1, segment_b, "0.00035"),
        clip_filter(2, segment_c, "0.00022"),
        "[v0][v1][v2]concat=n=3:v=1:a=0[vbase]",
        # Converter enters first as a foreground editorial cut-out.
        "[3:v]format=rgba,scale=600:-1,setpts=PTS-STARTPTS[converter]",
        "[4:v]format=rgba,scale=650:-1,setpts=PTS-STARTPTS,split=2[workers_first][workers_payoff]",
        "[vbase][converter]overlay=x='1360+360*exp(-1.8*t)+10*sin(1.6*t)':y='465+7*sin(1.3*t)':enable='between(t,0.2,9.9)'[vconverter]",
        "[vconverter][workers_first]overlay=x='-165-390*exp(-1.8*(t-1.0))':y='590+7*sin(1.5*t)':enable='between(t,1.0,9.9)'[vworkers]",
        # Air-blast marks in the cutaway section: explicit graphic, not AI anatomy.
        "[vworkers]drawbox=x=880:y='820-180*sin(2.0*t)':w=14:h=250:color=0x9BE6FFFF@0.72:t=fill:enable='between(t,10.3,20.55)'[vair1]",
        "[vair1]drawbox=x=930:y='760-190*sin(2.0*t+1.1)':w=14:h=290:color=0x9BE6FFFF@0.72:t=fill:enable='between(t,10.3,20.55)'[vair2]",
        "[vair2]drawbox=x=980:y='830-170*sin(2.0*t+2.2)':w=14:h=230:color=0x9BE6FFFF@0.72:t=fill:enable='between(t,10.3,20.55)'[vair3]",
        "[vair3]drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='AIR BLAST':x=94:y=115:fontsize=38:fontcolor=0xDDF8FFFF:box=1:boxcolor=0x10202EBB:boxborderw=14:enable='between(t,10.4,20.45)'[vdiagram]",
        # Workers return as a small foreground witness in the world-changing payoff.
        "[vdiagram][workers_payoff]overlay=x='-80+10*sin(1.2*t)':y='625+5*sin(1.7*t)':enable='between(t,21.0,30.1)'[vpayoff]",
        "[vpayoff]drawbox=x='260+1250*(t-21)/9':y=920:w=300:h=8:color=0xF3B64DFF@0.8:t=fill:enable='between(t,21.0,30.1)'[vline]",
        f"[vline]subtitles={captions_path}:force_style='FontName=DejaVu Sans,FontSize=30,PrimaryColour=&H00FFFFFF,OutlineColour=&HAA000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=62'[vout]",
    ])

    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-n",
        "-loop", "1", "-framerate", "30", "-t", str(segment_a), "-i", str(visual_a),
        "-loop", "1", "-framerate", "30", "-t", str(segment_b), "-i", str(visual_b),
        "-loop", "1", "-framerate", "30", "-t", str(segment_c), "-i", str(visual_c),
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(converter),
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(workers),
        "-i", str(audio),
        "-filter_complex", filters,
        "-map", "[vout]", "-map", "5:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {output} ({total:.2f} seconds)")


if __name__ == "__main__":
    main()
