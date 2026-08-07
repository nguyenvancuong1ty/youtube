#!/usr/bin/env python3
"""Render the audio-locked Bessemer test entirely in the Industrial Atlas system."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"
ART = PROJECT / "art_direction"
ASSETS = PROJECT / "atlas_assets"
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
    output = PROJECT / "shot_001_vi_industrial_atlas_v8.mp4"
    city, materials, workflow = (ART / "master_city_atlas_v1.png", ART / "master_materials_atlas_v1.png", ART / "master_workflow_atlas_v1.png")
    bessemer, air, time_plate, outcomes = (ART / "master_bessemer_atlas_v1.png", ART / "master_air_process_atlas_v1.png", ART / "master_time_atlas_v1.png", ART / "master_outcomes_atlas_v1.png")
    tower, coal, ingot, worker, converter, ladle, truss, cart, stacks, city_block = (
        ASSETS / "tower_frame_layer.png", ASSETS / "coal_pile_layer.png", ASSETS / "steel_ingot_layer.png",
        ASSETS / "worker_layer.png", ASSETS / "converter_layer.png", ASSETS / "ladle_layer.png",
        ASSETS / "bridge_truss_layer.png", ASSETS / "rail_cart_layer.png", ASSETS / "factory_stack_layer.png", ASSETS / "city_block_layer.png",
    )
    required = (audio, city, materials, workflow, bessemer, air, time_plate, outcomes, tower, coal, ingot, worker, converter, ladle, truss, cart, stacks, city_block)
    if output.exists():
        sys.exit(f"Refusing to overwrite existing output: {output}")
    for path in required:
        if not path.exists():
            sys.exit(f"Missing input: {path}")
    total = duration_seconds(audio)

    # Boundaries are from narration_vi_30s_phrase_anchors.json.
    beats = [
        (city, 3.515, "0.00024"), (materials, 3.285, "0.00032"), (workflow, 1.229, "0.00028"),
        (bessemer, 1.469, "0.00030"), (bessemer, 2.512, "0.00040"), (air, 4.735, "0.00032"),
        (time_plate, 2.932, "0.00025"), (outcomes, 4.856, "0.00029"), (bessemer, 2.456, "0.00022"),
        (city, round(total - 26.989, 3), "0.00036"),
    ]
    if abs(sum(item[1] for item in beats) - total) > 0.03:
        sys.exit("Audio-locked beat durations do not add up.")

    def clip(index: int, seconds: float, zoom: str) -> str:
        return (
            f"[{index}:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
            f"zoompan=z='min(zoom+{zoom},1.08)':d=1:s=1920x1080:fps=30,trim=duration={seconds},setpts=PTS-STARTPTS[v{index}]"
        )

    filters = [clip(index, seconds, zoom) for index, (_, seconds, zoom) in enumerate(beats)]
    filters.append("".join(f"[v{index}]" for index in range(10)) + "concat=n=10:v=1:a=0[vbase]")
    filters += [
        "[10:v]format=rgba,scale=470:-1,setpts=PTS-STARTPTS,split=2[tower_intro][tower_city]",
        "[11:v]format=rgba,scale=430:-1,setpts=PTS-STARTPTS[coal]",
        "[12:v]format=rgba,scale=340:-1,setpts=PTS-STARTPTS[ingot]",
        "[13:v]format=rgba,scale=440:-1,setpts=PTS-STARTPTS,split=2[worker_mat][worker_workflow]",
        "[14:v]format=rgba,scale=470:-1,setpts=PTS-STARTPTS,split=2[converter_hero][converter_return]",
        "[15:v]format=rgba,scale=430:-1,setpts=PTS-STARTPTS[ladle]",
        "[16:v]format=rgba,scale=650:-1,setpts=PTS-STARTPTS[truss]",
        "[17:v]format=rgba,scale=380:-1,setpts=PTS-STARTPTS[cart]",
        "[18:v]format=rgba,scale=370:-1,setpts=PTS-STARTPTS[stacks]",
        "[19:v]format=rgba,scale=500:-1,setpts=PTS-STARTPTS[cityblock]",
        "[vbase][tower_intro]overlay=x='1360+360*exp(-2.3*(t-1.571))':y='405+6*sin(1.3*t)':enable='between(t,1.571,3.301)'[p1]",
        "[p1][coal]overlay=x='1030+12*sin(1.7*t)':y='675+6*sin(1.5*t)':enable='between(t,3.515,6.800)'[p2]",
        "[p2][ingot]overlay=x='1480+240*exp(-2.3*(t-4.827))':y='610+5*sin(1.4*t)':enable='between(t,4.827,6.587)'[p3]",
        "[p3][worker_mat]overlay=x='-95+250*exp(-2.2*(t-5.20))':y='615+4*sin(1.6*t)':enable='between(t,5.20,6.800)'[p4]",
        "[p4][worker_workflow]overlay=x='100+8*sin(1.4*t)':y='610+5*sin(1.7*t)':enable='between(t,6.800,8.029)'[p5]",
        "[p5][converter_hero]overlay=x='1280+290*exp(-2.8*(t-8.029))':y='450+5*sin(1.5*t)':enable='between(t,8.029,9.498)'[p6]",
        "[p6][ladle]overlay=x='780+350*exp(-2.1*(t-9.498))':y='205+5*sin(1.7*t)':enable='between(t,9.498,12.010)'[p7]",
        "[p7]drawbox=x=875:y='835-155*sin(2.1*t)':w=12:h=245:color=0x487C82FF@0.72:t=fill:enable='between(t,12.010,14.104)'[p8]",
        "[p8]drawbox=x=925:y='790-170*sin(2.1*t+1.1)':w=12:h=280:color=0x487C82FF@0.72:t=fill:enable='between(t,12.010,14.104)'[p9]",
        "[p9]drawbox=x='1100+42*sin(7*t)':y='745-95*sin(5*t)':w=10:h=10:color=0xD86A36FF@0.88:t=fill:enable='between(t,14.390,16.469)'[p10]",
        "[p10]drawbox=x=620:y=600:w='25+260*(t-16.745)':h=10:color=0xB9904BFF@0.85:t=fill:enable='between(t,16.745,19.405)'[p11]",
        "[p11][cart]overlay=x='-300+570*(t-20.424)':y='670+5*sin(1.4*t)':enable='between(t,20.424,21.805)'[p12]",
        "[p12][truss]overlay=x='620+10*sin(1.2*t)':y='555+5*sin(1.5*t)':enable='between(t,22.035,24.330)'[p13]",
        "[p13][stacks]overlay=x='90+250*exp(-2.1*(t-24.533))':y='470+5*sin(1.4*t)':enable='between(t,24.533,26.698)'[p14]",
        "[p14][converter_return]overlay=x='1330+250*exp(-2.2*(t-24.533))':y='500+4*sin(1.6*t)':enable='between(t,24.533,26.698)'[p15]",
        "[p15][cityblock]overlay=x='1050+250*exp(-2.0*(t-27.696))':y='545+4*sin(1.5*t)':enable='between(t,27.696,30.233)'[p16]",
        "[p16][tower_city]overlay=x='1390+330*exp(-2.0*(t-27.900))':y='390+5*sin(1.3*t)':enable='between(t,27.900,30.233)'[p17]",
    ]
    current = "[p17]"

    def tag(text: str, start: float, end: float, x: int, y: int, color: str) -> None:
        nonlocal current
        index = len(filters)
        panel, result = f"[panel{index}]", f"[tag{index}]"
        enable = f"between(t,{start},{end})"
        filters.append(f"{current}drawbox=x={x-12}:y={y-10}:w=350:h=57:color=0xF1EBDCFF@0.90:t=fill:enable='{enable}'{panel}")
        filters.append(f"{panel}drawtext=fontfile={FONT}:text='{text}':x={x}:y={y}:fontsize=28:fontcolor=0x1B3145FF:enable='{enable}'{result}")
        current = result

    tag("STEEL: EXPENSIVE", 0.000, 1.387, 90, 110, "1B3145")
    tag("SKYSCRAPERS", 1.571, 3.301, 90, 110, "1B3145")
    tag("1 TON", 4.827, 6.587, 90, 110, "1B3145")
    tag("BESSEMER", 8.029, 9.273, 90, 110, "9B513A")
    tag("MOLTEN IRON", 9.498, 11.753, 90, 110, "9B513A")
    tag("AIR BLAST", 12.010, 14.104, 90, 110, "487C82")
    tag("HOURS  →  MINUTES", 16.745, 19.405, 90, 110, "1B3145")
    tag("RAIL  •  BRIDGE  •  CITY", 20.424, 24.330, 90, 110, "1B3145")
    tag("THE MODERN WORLD", 24.533, 26.698, 90, 110, "9B513A")
    tag("CITIES RISE", 27.696, 30.067, 90, 110, "1B3145")
    filters.append(f"{current}null[vout]")

    command = ["ffmpeg", "-hide_banner", "-nostdin", "-n"]
    for path, seconds, _ in beats:
        command += ["-loop", "1", "-framerate", "30", "-t", str(seconds), "-i", str(path)]
    for asset in (tower, coal, ingot, worker, converter, ladle, truss, cart, stacks, city_block):
        command += ["-loop", "1", "-framerate", "30", "-t", str(total), "-i", str(asset)]
    command += [
        "-i", str(audio), "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "20:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {output} ({total:.2f} seconds)")


if __name__ == "__main__":
    main()
