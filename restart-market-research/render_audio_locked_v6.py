#!/usr/bin/env python3
"""Render the Bessemer test from real audio phrase anchors, with no captions."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def duration_seconds(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def main() -> None:
    audio = PROJECT / "narration_vi_30s.mp3"
    output = PROJECT / "shot_001_vi_audio_locked_v6.mp4"
    city = PROJECT / "visual_01_city_dream.png"
    coal = PROJECT / "visual_02_coal_iron.png"
    workflow = PROJECT / "visual_03_old_workflow.png"
    molten = PROJECT / "visual_04_molten_pour.png"
    clock = PROJECT / "visual_05_clock_transform.png"
    bessemer = ROOT / "visual_tests" / "flux_klein_bessemer_keyframe_001.png"
    cutaway = PROJECT / "visual_02_converter_cutaway.png"
    world = PROJECT / "visual_03_steel_world.png"
    workers = PROJECT / "assets" / "workers_layer.png"
    converter = PROJECT / "assets" / "converter_layer.png"
    required = (audio, city, coal, workflow, molten, clock, bessemer, cutaway, world, workers, converter)
    if output.exists():
        sys.exit(f"Refusing to overwrite existing output: {output}")
    for path in required:
        if not path.exists():
            sys.exit(f"Missing input: {path}")

    total = duration_seconds(audio)
    # Boundaries come from the transcribed non-silent audio anchors.
    beats = [
        (city, 3.515, "0.00028"),      # expensive steel / skyscraper dream
        (coal, 3.285, "0.00038"),      # time, coal, labour
        (workflow, 1.229, "0.00035"),  # old process
        (bessemer, 1.469, "0.00036"),  # Bessemer appears
        (molten, 2.512, "0.00040"),    # pouring molten iron
        (cutaway, 4.735, "0.00042"),   # air / oxygen / heat
        (clock, 2.932, "0.00032"),     # hours become minutes
        (world, 4.856, "0.00028"),     # rail / bridge / building frame
        (bessemer, 2.456, "0.00024"),  # one furnace changes the world
        (world, round(total - 26.989, 3), "0.00042"),  # cities rise
    ]
    if abs(sum(seconds for _, seconds, _ in beats) - total) > 0.03:
        sys.exit("Audio-locked beats do not total the narration duration.")

    def clip_filter(index: int, seconds: float, zoom: str) -> str:
        return (
            f"[{index}:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,zoompan=z='min(zoom+{zoom},1.10)':d=1:s=1920x1080:fps=30,"
            f"trim=duration={seconds},setpts=PTS-STARTPTS[v{index}]"
        )

    filters = [clip_filter(index, seconds, zoom) for index, (_, seconds, zoom) in enumerate(beats)]
    filters.append("".join(f"[v{index}]" for index in range(len(beats))) + f"concat=n={len(beats)}:v=1:a=0[vbase]")
    filters += [
        "[10:v]format=rgba,scale=620:-1,setpts=PTS-STARTPTS,split=2[workers_coal][workers_world]",
        "[11:v]format=rgba,scale=580:-1,setpts=PTS-STARTPTS[converter]",
        "[vbase][workers_coal]overlay=x='-145+8*sin(1.4*t)':y='585+5*sin(1.6*t)':enable='between(t,3.515,6.800)'[vworkers]",
        "[vworkers][converter]overlay=x='1345+310*exp(-2.5*(t-8.029))+7*sin(1.2*t)':y='475+5*sin(1.4*t)':enable='between(t,8.029,9.498)'[vconverter]",
    ]
    current = "[vconverter]"

    def tag(text: str, start: float, end: float, x: int, y: int, color: str) -> None:
        nonlocal current
        number = len(filters)
        panel, result = f"[p{number}]", f"[t{number}]"
        enable = f"between(t,{start},{end})"
        filters.append(f"{current}drawbox=x={x-14}:y={y-12}:w=320:h=62:color=0x101722@0.82:t=fill:enable='{enable}'{panel}")
        filters.append(f"{panel}drawtext=fontfile={FONT}:text='{text}':x={x}:y={y}:fontsize=30:fontcolor=0x{color}FF:enable='{enable}'{result}")
        current = result

    # Every tag starts with a spoken phrase from narration_vi_30s_phrase_anchors.json.
    tag("STEEL: EXPENSIVE", 0.000, 1.387, 90, 115, "F5C978")
    tag("SKYSCRAPERS", 1.571, 3.301, 1320, 115, "DDEBFF")
    tag("1850s", 3.515, 4.566, 90, 115, "C8D0DA")
    tag("1 TON", 4.827, 6.587, 90, 115, "F5C978")
    tag("COAL + LABOR", 6.800, 7.752, 1300, 115, "DDEBFF")
    tag("BESSEMER", 8.029, 9.273, 90, 115, "F5C978")
    tag("MOLTEN IRON", 9.498, 11.753, 90, 115, "FFB05B")
    tag("AIR BLAST", 12.010, 14.104, 1300, 115, "9BE6FF")
    tag("OXYGEN", 14.390, 15.375, 1300, 115, "9BE6FF")
    tag("HEAT UP", 15.695, 16.469, 1300, 115, "FFB05B")
    tag("HOURS  →  MINUTES", 16.745, 19.405, 90, 115, "F5C978")
    tag("RAIL", 20.424, 21.805, 90, 115, "F5C978")
    tag("BRIDGE + FRAME", 22.035, 24.330, 90, 115, "F5C978")
    tag("THE MODERN WORLD", 24.533, 26.698, 90, 115, "DDEBFF")
    tag("CITIES RISE", 27.696, 30.067, 1300, 115, "DDEBFF")

    filters += [
        # Small actions are bound to the same real anchors as the tags.
        f"{current}drawbox=x=1370:y='830-105*(t-1.571)':w=9:h='55+105*(t-1.571)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,1.571,3.301)'[tower1]",
        "[tower1]drawbox=x=1440:y='850-75*(t-2.100)':w=9:h='45+75*(t-2.100)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,2.100,3.301)'[tower2]",
        "[tower2]drawbox=x=865:y='820-165*sin(2.2*t)':w=13:h=245:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,12.010,14.104)'[air1]",
        "[air1]drawbox=x=915:y='770-175*sin(2.2*t+1.1)':w=13:h=285:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,12.010,14.104)'[air2]",
        "[air2]drawbox=x=965:y='830-150*sin(2.2*t+2.2)':w=13:h=225:color=0x9BE6FFFF@0.74:t=fill:enable='between(t,12.010,14.104)'[air3]",
        "[air3]drawbox=x='1080+50*sin(7*t)':y='730-120*sin(5*t)':w=9:h=9:color=0xFFB04DFF@0.90:t=fill:enable='between(t,14.390,15.375)'[spark1]",
        "[spark1]drawbox=x='1170+65*sin(6*t+1.2)':y='700-100*sin(4*t+0.5)':w=7:h=7:color=0xFFB04DFF@0.90:t=fill:enable='between(t,15.695,16.469)'[spark2]",
        "[spark2]drawbox=x=655:y=500:w='30+250*(t-16.745)':h=10:color=0xF5C978FF@0.86:t=fill:enable='between(t,16.745,19.405)'[clockline]",
        "[clockline][workers_world]overlay=x='-60+7*sin(1.1*t)':y='630+5*sin(1.5*t)':enable='between(t,20.424,30.233)'[vworld]",
        "[vworld]drawbox=x='170+1270*(t-20.424)/3.906':y=918:w=310:h=8:color=0xF0B347FF@0.86:t=fill:enable='between(t,20.424,24.330)'[rail]",
        "[rail]drawbox=x=1335:y='840-88*(t-27.696)':w=9:h='60+88*(t-27.696)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,27.696,30.233)'[city1]",
        "[city1]drawbox=x=1410:y='855-70*(t-27.900)':w=9:h='45+70*(t-27.900)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,27.900,30.233)'[city2]",
        "[city2]drawbox=x=1485:y='820-110*(t-28.100)':w=9:h='80+110*(t-28.100)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,28.100,30.233)'[vout]",
    ]

    command = ["ffmpeg", "-hide_banner", "-nostdin", "-n"]
    for path, seconds, _ in beats:
        command += ["-loop", "1", "-framerate", "30", "-t", str(seconds), "-i", str(path)]
    command += [
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(workers),
        "-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(converter),
        "-i", str(audio), "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "12:a:0", "-c:v", "libx264", "-preset", "medium",
        "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {output} ({total:.2f} seconds; audio-locked)")


if __name__ == "__main__":
    main()
