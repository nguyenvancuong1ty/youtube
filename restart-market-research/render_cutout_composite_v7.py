#!/usr/bin/env python3
"""Composite the V6 cutout pack as independently moving 2.5D planes."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"
SOURCE = PROJECT / "shot_001_vi_audio_locked_v6.mp4"
OUTPUT = PROJECT / "shot_001_vi_2p5d_cutouts_v7.mp4"


def duration_seconds(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def main() -> None:
    assets = PROJECT / "assets"
    tower = assets / "tower_frame_layer.png"
    coal = assets / "coal_pile_layer.png"
    ingot = assets / "steel_ingot_layer.png"
    truss = assets / "bridge_truss_layer.png"
    stacks = assets / "factory_stack_layer.png"
    if OUTPUT.exists():
        sys.exit(f"Refusing to overwrite existing output: {OUTPUT}")
    for path in (SOURCE, tower, coal, ingot, truss, stacks):
        if not path.exists():
            sys.exit(f"Missing input: {path}")
    total = duration_seconds(SOURCE)

    filters = ";".join([
        "[1:v]format=rgba,scale=510:-1,setpts=PTS-STARTPTS,split=2[tower_intro][tower_payoff]",
        "[2:v]format=rgba,scale=470:-1,setpts=PTS-STARTPTS[coal]",
        "[3:v]format=rgba,scale=390:-1,setpts=PTS-STARTPTS[ingot]",
        "[4:v]format=rgba,scale=760:-1,setpts=PTS-STARTPTS[truss]",
        "[5:v]format=rgba,scale=410:-1,setpts=PTS-STARTPTS[stacks]",
        # Each overlay has its own speed and timing: foreground > midground > background.
        "[0:v][tower_intro]overlay=x='1370+420*exp(-2.2*(t-1.571))+10*sin(1.2*t)':y='385+7*sin(1.4*t)':enable='between(t,1.571,3.301)'[v1]",
        "[v1][coal]overlay=x='1010+20*sin(1.8*t)':y='690+8*sin(1.5*t)':enable='between(t,3.515,6.800)'[v2]",
        "[v2][ingot]overlay=x='1440+280*exp(-2.5*(t-4.827))+6*sin(1.3*t)':y='580+5*sin(1.7*t)':enable='between(t,4.827,6.587)'[v3]",
        "[v3][truss]overlay=x='560+15*sin(1.1*t)':y='535+5*sin(1.6*t)':enable='between(t,22.035,24.330)'[v4]",
        "[v4][stacks]overlay=x='95+260*exp(-2.0*(t-24.533))+8*sin(1.0*t)':y='430+5*sin(1.5*t)':enable='between(t,24.533,26.698)'[v5]",
        "[v5][tower_payoff]overlay=x='1190+420*exp(-2.1*(t-27.696))+8*sin(1.2*t)':y='400+6*sin(1.4*t)':enable='between(t,27.696,30.233)'[vout]",
    ])
    command = ["ffmpeg", "-hide_banner", "-nostdin", "-n", "-i", str(SOURCE)]
    for asset in (tower, coal, ingot, truss, stacks):
        command += ["-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(asset)]
    command += [
        "-filter_complex", filters, "-map", "[vout]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", str(OUTPUT),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
