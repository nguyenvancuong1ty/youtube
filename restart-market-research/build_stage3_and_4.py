#!/usr/bin/env python3
"""
Generate Stage 3 (Timeline Transcription & Captions) and Stage 4 (Shot Plan)
for ocean_friend_vi project.
"""
import json
import re
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROD_DIR = BASE_DIR / "production" / "ocean_friend_vi"
SCRIPT_FILE = PROD_DIR / "narration_vi_v2_cot.txt"
AUDIO_FILE = PROD_DIR / "narration_vi_v2_cot_narration.mp3"


def get_audio_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(res.stdout.strip())


def format_srt_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis >= 1000:
        millis = 999
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def main():
    total_dur = get_audio_duration(AUDIO_FILE)
    text = SCRIPT_FILE.read_text(encoding="utf-8").strip()

    # Split paragraphs and sentences
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    all_sentences = []
    for p_idx, p in enumerate(paragraphs, 1):
        s_list = [s.strip() for s in re.split(r'(?<=[.?!:])\s+', p) if s.strip()]
        for s in s_list:
            all_sentences.append({"paragraph": p_idx, "text": s})

    # Weighted timing by character/word count
    weights = [len(item["text"]) + 8 for item in all_sentences]
    total_weight = sum(weights)
    
    current_time = 0.0
    timeline = []
    srt_lines = []

    for idx, item in enumerate(all_sentences, 1):
        s_dur = (weights[idx - 1] / total_weight) * total_dur
        start_t = current_time
        end_t = min(total_dur, start_t + s_dur)
        current_time = end_t

        timeline_item = {
            "shot_id": f"SHOT_{idx:02d}",
            "start": round(start_t, 3),
            "end": round(end_t, 3),
            "duration": round(end_t - start_t, 3),
            "paragraph": item["paragraph"],
            "text": item["text"]
        }
        timeline.append(timeline_item)

        # SRT format
        srt_lines.append(str(idx))
        srt_lines.append(f"{format_srt_time(start_t)} --> {format_srt_time(end_t)}")
        srt_lines.append(item["text"])
        srt_lines.append("")

    # Save JSON timeline
    json_path = PROD_DIR / "timeline_transcript_vi.json"
    json_path.write_text(json.dumps({"total_duration": total_dur, "shots": timeline}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[*] Wrote {json_path}")

    # Save SRT
    srt_path = PROD_DIR / "captions_vi.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[*] Wrote {srt_path}")

    # Generate Stage 4 Visual Beat Plan & Shot Breakdown
    shot_md = []
    shot_md.append("# Stage 4: Shot Breakdown & Visual Beat Plan")
    shot_md.append(f"**Project**: Ocean friend VI (`ocean_friend_vi`)\n")
    shot_md.append(f"**Total Timeline**: {total_dur:.2f}s | **Total Shots**: {len(timeline)} shots | **Avg Shot Duration**: {total_dur/len(timeline):.2f}s\n")
    shot_md.append("Rule: Every shot has exactly one visual action, clear start/end framing, on-screen kinetic graphics, and sound design cues.\n")
    shot_md.append("| Shot | Time (s) | Voice Text | Visual Action & Start/End State | Graphic Overlay / Data | SFX Cue |")
    shot_md.append("| :--- | :--- | :--- | :--- | :--- | :--- |")

    visual_actions = [
        ("3D Globe spins fast, zooms from space directly to a tiny pin in South Pacific.", "2.700 km to land", "Whoosh + space hum"),
        ("Camera drops down into deep blue ocean; floating lifebuoy lands with a splash.", "POINT NEMO - OCEANIC POLE", "Water splash"),
        ("Graphic map shows distances to New Zealand, Antarctica, South America.", "2.688 KM ISO-CIRCLE", "Radar ping"),
        ("Camera tilts up to the stratosphere: ISS station passes overhead across stars.", "ISS ALTITUDE: 400 KM", "Satellite beep"),
        ("Split screen: 400km vs 2.700km comparative infographic scale.", "6X CLOSER TO SPACE", "Data tick"),
        ("Floating friend in orange lifebuoy relaxing under gentle sunset waves.", "SURVIVAL PROTOCOL 01", "Gentle wave lap"),
        ("Thermal camera cut: Red heat radiating from body into dark blue water.", "THERMODYNAMICS LAW", "Thermal beep"),
        ("Energy loss meter: Water heat conduction vs air bar graph shoots up.", "HEAT LOSS: 24X FASTER", "Gauge spike"),
        ("Body temperature drops: 37°C -> 35°C; capillary vessels constrict.", "CORE TEMP: 35°C", "Heartbeat alert"),
        ("Thermal silhouette: Arms & legs turn deep blue; blood pumps only to chest.", "VASOCONSTRICTION", "Muffled pulse"),
        ("Close-up of rigid hands gripping lifebuoy; shivering stops as muscles freeze.", "MOTOR LOCK: 100%", "Ice crack sound"),
        ("Sun rises intensely overhead; camera pans down to dry, cracked lips.", "HOUR 12: DEHYDRATION", "Sun heat sizzle"),
        ("Subject looks down at crystal-clear sparkling seawater temptation.", "TEMPTATION TRIGGER", "Temptation chime"),
        ("Thirst urgency meter: Red warning bar flashes across the frame.", "DEATH SENTENCE SIGNED", "Loud alarm chime"),
        ("Chemical diagram: Seawater 3.5% NaCl vs Kidney max 2.0% filtration limit.", "SEAWATER: 3.5% vs 2.0%", "Chemical scan sound"),
        ("3D Kidney animation: Water being pulled backwards from healthy cells.", "REVERSE OSMOSIS DRAIN", "Siphon suction"),
        ("Osmotic curve: Rapid cell dehydration rate climbing exponentially.", "NET FLUID LOSS", "Downward swoosh"),
        ("Cerebral cortex: Brain neurons shrinking under severe dehydration.", "ACUTE DELIRIUM", "Neural zap"),
        ("Hallucination effect: Holographic milk tea cup floats above the ocean.", "HALLUCINATION: MILK TEA", "Dreamy shimmer"),
        ("Family dinner hallucination floats in the mist then evaporates into sea spray.", "DISSOLVING ILLUSION", "Mist fade"),
        ("Top-down satellite view of Point Nemo: Ultra-clear azure waters.", "BIOLOGICAL DESERT", "Wind echo"),
        ("Microscopic scan: Zero plankton, ultra-low chlorophyll concentration.", "CHLOROPHYLL: ~0.00 ug/L", "Microscope click"),
        ("A piece of driftwood and lifebuoy floating: creating an artificial oasis.", "FLOATING OASIS EFFECT", "Ripples"),
        ("Dark deep water perspective: A large silhouette rises from the abyss.", "OCEANIC WHITETIP SHARK", "Low sinister cello"),
        ("Camera tracks Oceanic Whitetip Shark cruising slowly, large rounded dorsal fin.", "C. LONGIMANUS DETECTED", "Deep ocean hum"),
        ("Shark circles the floating lifebuoy in a wide, methodical 360-degree loop.", "PATIENT PREDATOR", "Circular whoosh"),
        ("Infographic overlay: Ampullae of Lorenzini pores on shark snout glowing cyan.", "ELECTRO-RECEPTOR SCAN", "Sonar ping"),
        ("Heartbeat frequency bar on HUD: Subject's tachycardia detected by shark.", "HEART RATE: 140 BPM", "Rapid heartbeat"),
        ("Close-up of shark eye staring upward, motionless waiting in the blue.", "OPPORTUNISTIC STRIKE: HOLD", "Tension riser"),
        ("Day 3 time-lapse: Sun rotates twice across sky; stormy swells crash.", "HOUR 48 - DAY 3", "Clock warp"),
        ("Macro shot of skin: Epidermal stratum corneum breaking down.", "MACERATION IN PROGRESS", "Skin burn sizzle"),
        ("Salt crystals encrusting open sores; seawater splashing over inflamed skin.", "SALT CORROSION", "Stinging zap"),
        ("Wide 360-degree drone pan: completely flat horizon in every direction.", "HORIZON: 360° VOID", "Hollow wind rumbled"),
        ("Zero landmarks: compass spins erratically on screen.", "ZERO SPATIAL ANCHORS", "Compass rattle"),
        ("Brain sensory processing network shuts down from lack of stimuli.", "SENSORY DEPRIVATION CRASH", "Static noise"),
        ("Calendar page tearing apart: Time and space perception collapse.", "TEMPORAL DISORIENTATION", "Clock shatter"),
        ("High-angle shot: Golden hour light fades into twilight over the ocean.", "HOUR 72: ENDURANCE LIMIT", "Warm cello chime"),
        ("Human silhouette looks at vast cosmic starfield reflecting on calm sea.", "HUMILITY BEFORE NATURE", "Ambient synth pad"),
        ("Evolution tree diagram: Fish fins -> Primate hands -> Modern human brain.", "EVOLUTIONARY TRADE-OFF", "Evolution click"),
        ("Human brain energy meter: 20% total metabolic cost of intelligence.", "BRAIN COST: 20% ENERGY", "Energy pulse"),
        ("Metaphorical animation: Tiny blade of grass against giant blender blades.", "NATURAL FORCES SCALE", "Mechanical whirr"),
        ("Primate on land with tools vs Naked human floating in ocean comparison.", "HABITAT MISMATCH", "Comparison snap"),
        ("Humorous 2D comic: Friends hiking on mountain vs Swallowed by ocean.", "STICK TO HIKING", "Comedy pop"),
        ("Ocean waves crash down with title: 'The Ocean Never Jokes'.", "THE OCEAN NEVER JOKES", "Heavy wave crash"),
        ("Interactive question card: 'How many hours would your friend last?'.", "SURVIVAL ESTIMATE: ? HRS", "Interactive chime"),
        ("Comment callout box: 'Tag your best friend below!' animated arrow.", "TAG YOUR BEST FRIEND", "Button click"),
        ("Outro end-screen with Subscribe button, Like bell, and Next Video teaser.", "LIKE & SUBSCRIBE", "Success fanfare")
    ]

    for idx, (t_item, v_info) in enumerate(zip(timeline, visual_actions), 1):
        action, graphic, sfx = v_info
        row = f"| **{t_item['shot_id']}** | `{t_item['start']:06.2f}–{t_item['end']:06.2f}` ({t_item['duration']:.1f}s) | \"{t_item['text']}\" | {action} | `{graphic}` | {sfx} |"
        shot_md.append(row)

    shot_plan_file = PROD_DIR / "shot_plan_stage4.md"
    shot_plan_file.write_text("\n".join(shot_md), encoding="utf-8")
    print(f"[*] Wrote {shot_plan_file}")


if __name__ == "__main__":
    main()
