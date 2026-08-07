#!/usr/bin/env python3
"""Render an 11-beat editorial version of the Bessemer visual prototype."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"


def duration_seconds(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def main() -> None:
    audio = PROJECT / "narration_vi_30s.mp3"
    output = PROJECT / "shot_001_vi_11beats_v4.mp4"
    converter = PROJECT / "assets" / "converter_layer.png"
    workers = PROJECT / "assets" / "workers_layer.png"
    captions = PROJECT / "captions_vi.srt"
    city = PROJECT / "visual_01_city_dream.png"
    coal = PROJECT / "visual_02_coal_iron.png"
    old_workflow = PROJECT / "visual_03_old_workflow.png"
    molten = PROJECT / "visual_04_molten_pour.png"
    clock = PROJECT / "visual_05_clock_transform.png"
    steelworks = ROOT / "visual_tests" / "flux_klein_bessemer_keyframe_001.png"
    cutaway = PROJECT / "visual_02_converter_cutaway.png"
    steel_world = PROJECT / "visual_03_steel_world.png"

    if output.exists():
        sys.exit(f"Refusing to overwrite existing output: {output}")
    for path in (audio, converter, workers, captions, city, coal, old_workflow, molten, clock, steelworks, cutaway, steel_world):
        if not path.exists():
            sys.exit(f"Missing input: {path}")

    total = duration_seconds(audio)
    beats = [
        (city, 2.7, "0.00022"),       # 01
        (city, 2.8, "0.00042"),       # 02
        (coal, 2.5, "0.00038"),       # 03
        (old_workflow, 2.2, "0.00026"),  # 04
        (steelworks, 2.2, "0.00030"), # 05
        (molten, 2.6, "0.00035"),     # 06
        (cutaway, 2.4, "0.00028"),    # 07
        (cutaway, 3.4, "0.00046"),    # 08
        (clock, 2.6, "0.00026"),      # 09
        (steel_world, 3.1, "0.00022"),  # 10
        (steel_world, round(total - 26.5, 3), "0.00042"),  # 11
    ]
    if abs(sum(seconds for _, seconds, _ in beats) - total) > 0.02:
        sys.exit("Beat timing does not match narration duration.")

    def clip_filter(index: int, seconds: float, zoom: str) -> str:
        fade = min(0.18, seconds / 5)
        return (
            f"[{index}:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,zoompan=z='min(zoom+{zoom},1.10)':d=1:s=1920x1080:fps=30,"
            f"trim=duration={seconds},fade=t=in:st=0:d={fade},"
            f"fade=t=out:st={seconds-fade}:d={fade},setpts=PTS-STARTPTS[v{index}]"
        )

    filters = [clip_filter(index, seconds, zoom) for index, (_, seconds, zoom) in enumerate(beats)]
    filters += [
        "".join(f"[v{index}]" for index in range(len(beats))) + f"concat=n={len(beats)}:v=1:a=0[vbase]",
        "[11:v]format=rgba,scale=620:-1,setpts=PTS-STARTPTS,split=2[workers_material][workers_world]",
        "[12:v]format=rgba,scale=570:-1,setpts=PTS-STARTPTS[converter]",
        "[vbase][workers_material]overlay=x='-140+8*sin(1.4*t)':y='560+4*sin(1.8*t)':enable='between(t,5.5,8.0)'[vmaterials]",
        "[vmaterials][converter]overlay=x='1340+300*exp(-2.0*(t-10.2))+8*sin(1.4*t)':y='470+5*sin(1.6*t)':enable='between(t,10.2,12.4)'[vreveal]",
        # Process marks: FFmpeg-generated, deliberate and fact-checkable.
        "[vreveal]drawbox=x=865:y='820-160*sin(2.2*t)':w=13:h=245:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,15.0,20.8)'[vair1]",
        "[vair1]drawbox=x=915:y='770-170*sin(2.2*t+1.1)':w=13:h=285:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,15.0,20.8)'[vair2]",
        "[vair2]drawbox=x=965:y='830-150*sin(2.2*t+2.2)':w=13:h=225:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,15.0,20.8)'[vair3]",
        "[vair3]drawbox=x='1080+50*sin(7*t)':y='730-120*sin(5*t)':w=9:h=9:color=0xFFB04DFF@0.9:t=fill:enable='between(t,17.4,20.8)'[vspark1]",
        "[vspark1]drawbox=x='1170+65*sin(6*t+1.2)':y='700-100*sin(4*t+0.5)':w=7:h=7:color=0xFFB04DFF@0.9:t=fill:enable='between(t,17.4,20.8)'[vspark2]",
        # Cover Flux's hallucinated lettering before placing deterministic labels.
        "[vspark2]drawbox=x=180:y=390:w=720:h=260:color=0x101825@0.94:t=fill:enable='between(t,20.8,23.4)'[vclockpanel]",
        "[vclockpanel]drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='HOURS  →  MINUTES':x=245:y=485:fontsize=53:fontcolor=0xF5D49AFF:enable='between(t,20.8,23.4)'[vclocklabel]",
        "[vclocklabel][workers_world]overlay=x='-60+7*sin(1.1*t)':y='630+5*sin(1.5*t)':enable='between(t,23.4,30.24)'[vworld]",
        "[vworld]drawbox=x='250+1260*(t-23.4)/6.84':y=918:w=310:h=8:color=0xF0B347FF@0.85:t=fill:enable='between(t,23.4,30.24)'[vrail]",
        "[vrail]drawbox=x=1340:y='820-75*(t-26.5)':w=8:h='80+75*(t-26.5)':color=0xE6D0A1FF@0.75:t=fill:enable='between(t,26.5,30.24)'[vheight1]",
        "[vheight1]drawbox=x=1410:y='780-92*(t-26.5)':w=8:h='120+92*(t-26.5)':color=0xE6D0A1FF@0.75:t=fill:enable='between(t,26.5,30.24)'[vheight2]",
        "[vheight2]drawbox=x=1480:y='840-58*(t-26.5)':w=8:h='60+58*(t-26.5)':color=0xE6D0A1FF@0.75:t=fill:enable='between(t,26.5,30.24)'[vheight3]",
    ]
    captions_path = str(captions).replace("\\", "\\\\").replace(":", "\\:")
    filters.append(
        f"[vheight3]subtitles={captions_path}:force_style='FontName=DejaVu Sans,FontSize=30,PrimaryColour=&H00FFFFFF,OutlineColour=&HAA000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=62'[vout]"
    )

    command = ["ffmpeg", "-hide_banner", "-nostdin", "-n"]
    for path, seconds, _ in beats:
        command += ["-loop", "1", "-framerate", "30", "-t", str(seconds), "-i", str(path)]
    command += [
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(workers),
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(converter),
        "-i", str(audio), "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "13:a:0", "-c:v", "libx264", "-preset", "medium",
        "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {output} ({total:.2f} seconds, {len(beats)} beats)")


if __name__ == "__main__":
    main()
