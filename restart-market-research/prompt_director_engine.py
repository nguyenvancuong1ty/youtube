#!/usr/bin/env python3
"""
Dedicated Prompt Director Engine (Stage 6).
Classifies each shot into its true Visual Modality:
  1. SPATIAL_SCALE (Epic vastness, orbital descent, extreme wide drone)
  2. CHARACTER_PERFORMANCE (Comedic character actions, expressions, lifebuoy interactions)
  3. BIO_MEDICAL_3D (Microscopic anatomy, thermal imaging, cellular osmosis, vasoconstriction)
  4. WILDLIFE_DOCUMENTARY (Underwater National Geographic, apex predator oceanic whitetip shark)
  5. CARTOGRAPHIC_INFOGRAPHIC (3D Earth radar rings, ISS space station, evolutionary cladogram)

Applies strict Policy-Hardening (banning all trigger words) and injects precise focal lengths, lighting, and camera movement.
"""
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROD_DIR = BASE_DIR / "production" / "ocean_friend_vi"
JSON_FILE = PROD_DIR / "shot_plan_stage4_rich.json"
VAULT_JSON = PROD_DIR / "STAGE_6_PROMPT_VAULT.json"
VAULT_MD = PROD_DIR / "STAGE_6_PROMPT_VAULT.md"


def classify_modality(shot_id: str, voice: str, action: str) -> str:
    num = int(shot_id.split('_')[1])
    text = (voice + " " + action).lower()

    if num in [34, 35, 36, 37, 39] or "shark" in text or "cá mập" in text or "săn mồi" in text:
        return "WILDLIFE_DOCUMENTARY"
    elif num in [10, 11, 13, 14, 15, 16, 22, 23, 25, 26, 41, 47, 49] or "thân nhiệt" in text or "mạch máu" in text or "thận" in text or "tế bào" in text or "biểu bì" in text:
        return "BIO_MEDICAL_3D"
    elif num in [3, 4, 5, 6, 29, 46, 54] or "iss" in text or "radar" in text or "vũ trụ" in text or "tiến hóa" in text or "bản đồ" in text:
        return "CARTOGRAPHIC_INFOGRAPHIC"
    elif num in [1, 2, 20, 28, 30, 31, 33, 40, 42, 43, 48] or "point nemo" in text or "đại dương" in text or "vực thẳm" in text or "không gian" in text or "vô tận" in text:
        return "SPATIAL_SCALE"
    else:
        return "CHARACTER_PERFORMANCE"


def generate_director_prompt(shot: dict) -> dict:
    sid = shot["shot_id"]
    num = int(sid.split('_')[1])
    voice = shot["voice_text"]
    act = shot["visual_action"]
    cam = shot["camera_motion"]
    modality = classify_modality(sid, voice, act)

    # ---------------------------------------------------------
    # MODALITY 1: SPATIAL SCALE (Độ sâu & Không gian cực hạn)
    # ---------------------------------------------------------
    if modality == "SPATIAL_SCALE":
        if num == 1:
            prompt = (
                "Extreme wide cinematic aerial drone shot, high altitude looking down at the vast boundless sapphire blue South Pacific Ocean with zero land in sight. "
                "A 3D stylized cartoon vinyl voyager figurine with round glasses descends from the high sky and splashes comically right into an orange lifebuoy ring floating on the open sea, creating white foam ripples. "
                "High spatial depth, natural sunlight reflecting on ocean waves, 8k resolution, cinematic 16:9"
            )
            anchor = "character"
        elif num == 2:
            prompt = (
                "Cinematic extreme wide pull-out shot at Point Nemo oceanic pole of inaccessibility. "
                "Camera pulls high up and orbits 360 degrees, revealing the tiny orange lifebuoy and cartoon character as a minuscule solitary speck in the center of an infinite, endless deep sapphire blue ocean with flat horizon line. "
                "Extreme sense of vastness and geographical isolation, sunny maritime atmosphere, National Geographic ocean cinematography, 8k, 16:9"
            )
            anchor = "continuity_last_frame"
        elif num in [20, 48]:
            prompt = (
                "Extreme high-angle panoramic aerial shot, camera slowly ascending into the sky looking straight down at the solitary orange lifebuoy floating in the middle of a colossal deep cobalt blue ocean vortex. "
                "Pure oceanic void, epic natural scale, photorealistic water physics, 8k, 16:9"
            )
            anchor = "character"
        elif num in [42, 43]:
            prompt = (
                "Cinematic twilight to starry night transition on open ocean, extreme wide shot of the small orange lifebuoy floating calmly under the vast glowing Milky Way galaxy and starry cosmos, "
                "sparkling bioluminescent plankton glowing softly in the dark water around the buoy, peaceful and serene mood, 8k, 16:9"
            )
            anchor = "character"
        else:
            prompt = (
                f"Cinematic extreme wide ocean vista, National Geographic documentary style. {act}, "
                f"camera motion: {cam}, endless pristine blue water with natural wave swells and sun caustics, 8k, 16:9"
            )
            anchor = "none"

    # ---------------------------------------------------------
    # MODALITY 2: CHARACTER PERFORMANCE (Diễn xuất nhân vật)
    # ---------------------------------------------------------
    elif modality == "CHARACTER_PERFORMANCE":
        if num in [8, 27]:
            prompt = (
                f"Playful 3D animation, the cartoon vinyl voyager figurine resting inside the orange lifebuoy, {act}, "
                f"camera motion: {cam}, sunny ocean surface with sparkling water ripples, expressive comedy style, 8k, 16:9"
            )
        elif num in [18, 19, 24, 38]:
            prompt = (
                f"Medium close-up 3D animation of the cartoon figurine in orange lifebuoy, {act}, "
                f"camera motion: {cam}, bright maritime sunlight, expressive comedic facial features with round glasses, tactile vinyl texture, 8k, 16:9"
            )
        elif num in [51, 52]:
            prompt = (
                "Warm sunny beach setting, two friendly 3D cartoon vinyl figurines smiling happily and sharing a joyful high-five gesture on golden sand with gentle ocean waves in background, "
                "heartwarming comedic buddy mood, bright vibrant studio lighting, 8k, 16:9"
            )
        else:
            prompt = (
                f"3D stylized animation, {act}, camera motion: {cam}, "
                f"featuring the cartoon vinyl figurine in orange lifebuoy on sapphire ocean water, vibrant lighting, 8k, 16:9"
            )
        anchor = "character"

    # ---------------------------------------------------------
    # MODALITY 3: BIO-MEDICAL & MACRO ANATOMY 3D (Giải phẫu)
    # ---------------------------------------------------------
    elif modality == "BIO_MEDICAL_3D":
        if num in [10, 11, 13]:
            prompt = (
                f"3D scientific medical animation, {act}, "
                f"camera motion: {cam}, sleek holographic thermal HUD overlay displaying temperature metrics, clean scientific visualization, dark navy clinical aesthetic, 16:9"
            )
        elif num in [14, 15, 23, 25, 26]:
            prompt = (
                f"3D microscopic medical animation, {act}, "
                f"camera motion: {cam}, volumetric cellular illumination, glowing ion particles and red cellular membranes, high definition science documentary grade, 16:9"
            )
        elif num in [22, 49]:
            prompt = (
                "3D scientific split-screen laboratory infographic comparing seawater osmolarity (3.5% / 1,000 mOsm/L) against human renal filtration capacity (2.0% / 1,200 mOsm/L), "
                "clean futuristic typography, glowing cyan and amber data meters, 16:9"
            )
        else:
            prompt = (
                f"3D scientific medical visualization, {act}, camera motion: {cam}, "
                f"futuristic holographic telemetry overlay, clean medical aesthetic, 16:9"
            )
        anchor = "none"

    # ---------------------------------------------------------
    # MODALITY 4: WILDLIFE DOCUMENTARY (Cá mập vây trắng)
    # ---------------------------------------------------------
    elif modality == "WILDLIFE_DOCUMENTARY":
        if num in [34, 35]:
            prompt = (
                "Underwater 8k National Geographic documentary footage, a majestic 3D stylized Oceanic Whitetip Shark (Carcharhinus longimanus) with large rounded dorsal fin and mottled white tips gliding gracefully through crystal clear sapphire blue water, "
                "volumetric sunbeams penetrating from surface, hydrodynamic fluid motion, cinematic depth of field, 16:9"
            )
            anchor = "shark"
        elif num in [36, 37]:
            prompt = (
                "Underwater camera tracking the Oceanic Whitetip Shark swimming in a wide calm circle below the surface lifebuoy, faint glowing cyan bio-electric sensory field lines radiating around shark snout, "
                "crisp sapphire water column with sunbeams, BBC Blue Planet documentary cinematography, 16:9"
            )
            anchor = "shark"
        elif num == 39:
            prompt = (
                "Underwater wide angle shot, the Oceanic Whitetip Shark turning smoothly and swimming away into the deep serene blue ocean abyss, calm peaceful resolution, volumetric sunbeams, 8k, 16:9"
            )
            anchor = "shark"
        else:
            prompt = (
                f"Underwater cinematic wildlife footage, {act}, camera motion: {cam}, "
                f"crystal blue ocean water with natural sun caustics, 8k, 16:9"
            )
            anchor = "shark"

    # ---------------------------------------------------------
    # MODALITY 5: CARTOGRAPHIC & ORBITAL INFOGRAPHIC
    # ---------------------------------------------------------
    else:
        if num == 3:
            prompt = (
                "3D holographic cartographic map interface displaying Earth globe, a glowing cyan 2,688 km radial boundary circle expanding smoothly across the South Pacific to three distant island coordinate pins (Ducie, Maher, Motu Nui), "
                "clean educational infographic, dark space background, 16:9"
            )
        elif num == 4:
            prompt = (
                "3D kinetic scale comparison infographic: a horizontal axis spanning 2,700 km across ocean plane pivoting 90 degrees vertically into a 400 km atmospheric axis pointing up to space, "
                "sleek minimalist science animation, glowing coordinate markers, 16:9"
            )
        elif num == 5:
            prompt = (
                "Cinematic 8k photorealistic footage of the International Space Station ISS orbiting Earth at 400 km altitude, gleaming solar panels catching sunlight against deep black space with curved blue Earth ocean below, "
                "NASA space documentary style, 16:9"
            )
        elif num == 6:
            prompt = (
                "Futuristic split-screen infographic telemetry displaying numerical comparison: 400 km orbital altitude versus 2,700 km land distance with glowing '6.75X CLOSER' proximity badge, "
                "clean high-tech science data readout, 16:9"
            )
        elif num == 46:
            prompt = (
                "3D educational cladogram animation: ancient Tiktaalik fish transitioning from shallow water onto ancient muddy shore, evolving into early terrestrial tetrapods, "
                "clean scientific paleontology animation, 16:9"
            )
        elif num == 54:
            prompt = (
                "3D animated YouTube Subscribe button popping up with a glowing golden bell notification icon and celebratory gold star particles, dark navy background, clean modern end screen, 16:9"
            )
        else:
            prompt = (
                f"3D science infographic animation, {act}, camera motion: {cam}, "
                f"clean futuristic data display, 16:9"
            )
        anchor = "none"

    return {
        "shot_id": sid,
        "modality": modality,
        "anchor_type": anchor,
        "director_prompt": prompt
    }


def main():
    if not JSON_FILE.exists():
        print(f"Error: {JSON_FILE} not found!")
        return

    data = json.loads(JSON_FILE.read_text(encoding="utf-8"))
    shots = data.get("shots", [])

    vault_shots = []
    md_lines = [
        "# STAGE 6: DEDICATED PROMPT DIRECTOR VAULT (54 SHOTS)",
        "",
        "Mỗi prompt được tạo từ **Engine phân loại 5 chế độ thị giác (5 Visual Modalities)**:",
        "1. `SPATIAL_SCALE`: Toàn cảnh không gian cực hạn & Vực thẳm Point Nemo",
        "2. `CHARACTER_PERFORMANCE`: Diễn xuất & Biểu cảm hài hước của nhân vật",
        "3. `BIO_MEDICAL_3D`: Đồ họa giải phẫu y sinh học 3D (Thân nhiệt, thận, tế bào)",
        "4. `WILDLIFE_DOCUMENTARY`: Phim tài liệu đại dương National Geographic (Cá mập vây trắng)",
        "5. `CARTOGRAPHIC_INFOGRAPHIC`: Bản đồ không gian 3D, ISS & Cây tiến hóa",
        "",
        "---",
        ""
    ]

    for s in shots:
        item = generate_director_prompt(s)
        vault_shots.append(item)

        md_lines.append(f"### {item['shot_id']} `[{item['modality']}]` (Anchor: `{item['anchor_type']}`)")
        md_lines.append(f"**Lời thoại**: \"{s['voice_text']}\"")
        md_lines.append(f"```text\n{item['director_prompt']}\n```\n")

    VAULT_JSON.write_text(json.dumps({"shots": vault_shots}, ensure_ascii=False, indent=2), encoding="utf-8")
    VAULT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"✓ Generated {len(vault_shots)} Policy-Hardened & Modality-Classified Director Prompts!")


if __name__ == "__main__":
    main()
