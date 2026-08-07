#!/usr/bin/env python3
"""Add word-synchronised editorial token choreography to the Bessemer test."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"
SOURCE = PROJECT / "shot_001_vi_11beats_v4.mp4"
OUTPUT = PROJECT / "shot_001_vi_visual_score_v5.mp4"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def main() -> None:
    if OUTPUT.exists():
        sys.exit(f"Refusing to overwrite existing output: {OUTPUT}")
    if not SOURCE.exists():
        sys.exit(f"Missing V4 source: {SOURCE}")

    filters: list[str] = []
    current = "[0:v]"

    def tag(text: str, start: float, end: float, x: int, y: int, color: str) -> None:
        """Place a short semantic token only while its matching words are spoken."""
        nonlocal current
        number = len(filters)
        panel = f"[panel{number}]"
        output = f"[tag{number}]"
        enable = f"between(t,{start},{end})"
        filters.append(
            f"{current}drawbox=x={x-14}:y={y-12}:w=310:h=62:color=0x101722@0.82:t=fill:enable='{enable}'{panel}"
        )
        filters.append(
            f"{panel}drawtext=fontfile={FONT}:text='{text}':x={x}:y={y}:fontsize=30:fontcolor=0x{color}FF:enable='{enable}'{output}"
        )
        current = output

    # The tags are deliberately sparse; shape motion between them carries the pace.
    tag("STEEL: EXPENSIVE", 0.45, 1.45, 92, 118, "F5C978")
    tag("SKYSCRAPERS", 1.35, 2.45, 1320, 125, "DDEBFF")
    tag("1 TON", 2.85, 3.70, 92, 118, "F5C978")
    tag("TIME", 3.65, 4.55, 92, 118, "DDEBFF")
    tag("COAL", 4.40, 5.30, 1310, 125, "F5C978")
    tag("LABOR", 5.10, 6.00, 1310, 125, "DDEBFF")
    tag("OLD PROCESS", 7.40, 9.10, 92, 118, "C8D0DA")
    tag("BESSEMER", 11.25, 12.40, 92, 118, "F5C978")
    tag("MOLTEN IRON", 15.00, 15.95, 92, 118, "FFB05B")
    tag("AIR", 16.45, 17.30, 1310, 125, "9BE6FF")
    tag("OXYGEN", 17.85, 18.80, 1310, 125, "9BE6FF")
    tag("IMPURITIES", 19.10, 20.15, 92, 118, "FFB05B")
    tag("RAIL", 23.00, 24.05, 92, 118, "F5C978")
    tag("BRIDGE", 23.85, 24.95, 340, 118, "F5C978")
    tag("CITY", 26.00, 27.10, 1310, 125, "DDEBFF")

    # Micro-events that translate verbs and state changes into motion.
    filters += [
        # Skyline is built, pauses, then completes in the payoff.
        f"{current}drawbox=x=1370:y='820-115*(t-1.30)':w=9:h='55+115*(t-1.30)':color=0xDDEBFFFF@0.75:t=fill:enable='between(t,1.30,2.45)'[tower1]",
        "[tower1]drawbox=x=1435:y='855-80*(t-1.80)':w=9:h='35+80*(t-1.80)':color=0xDDEBFFFF@0.75:t=fill:enable='between(t,1.80,2.80)'[tower2]",
        # A slow process line stretches while the old workflow is described.
        "[tower2]drawbox=x=120:y=250:w='120+170*(t-3.65)':h=8:color=0xDDEBFFFF@0.72:t=fill:enable='between(t,3.65,4.55)'[timeline]",
        "[timeline]drawbox=x='250+70*(t-4.40)':y=315:w=24:h=24:color=0x2F2520FF@0.90:t=fill:enable='between(t,4.40,5.30)'[coal1]",
        "[coal1]drawbox=x='335+60*(t-4.55)':y=350:w=20:h=20:color=0x2F2520FF@0.90:t=fill:enable='between(t,4.55,5.30)'[coal2]",
        "[coal2]drawbox=x='415+50*(t-4.70)':y=290:w=18:h=18:color=0x2F2520FF@0.90:t=fill:enable='between(t,4.70,5.30)'[coal3]",
        # The clock hand / minute conversion comes only after the process explanation.
        "[coal3]drawbox=x=655:y=510:w='20+260*(t-20.80)':h=10:color=0xF5C978FF@0.85:t=fill:enable='between(t,20.80,21.70)'[hoursweep]",
        "[hoursweep]drawbox=x=655:y=545:w='40+430*(t-21.70)':h=10:color=0x9BE6FFFF@0.88:t=fill:enable='between(t,21.70,22.60)'[minutesweep]",
        # Three named outcomes lock on as the final sentence names them.
        "[minutesweep]drawbox=x=130:y=210:w=9:h='50+170*(t-24.70)':color=0xF5C978FF@0.80:t=fill:enable='between(t,24.70,26.20)'[frame1]",
        "[frame1]drawbox=x=180:y=250:w=9:h='50+125*(t-24.90)':color=0xF5C978FF@0.80:t=fill:enable='between(t,24.90,26.20)'[frame2]",
        "[frame2]drawbox=x=230:y=185:w=9:h='70+205*(t-25.10)':color=0xF5C978FF@0.80:t=fill:enable='between(t,25.10,26.55)'[frame3]",
        "[frame3]drawbox=x=1380:y='840-105*(t-26.00)':w=10:h='60+105*(t-26.00)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,26.00,30.23)'[city1]",
        "[city1]drawbox=x=1450:y='850-82*(t-26.35)':w=10:h='50+82*(t-26.35)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,26.35,30.23)'[city2]",
        "[city2]drawbox=x=1520:y='820-132*(t-26.70)':w=10:h='80+132*(t-26.70)':color=0xDDEBFFFF@0.76:t=fill:enable='between(t,26.70,30.23)'[vout]",
    ]

    command = [
        "ffmpeg", "-hide_banner", "-nostdin", "-n", "-i", str(SOURCE),
        "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", str(OUTPUT),
    ]
    subprocess.run(command, check=True)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
