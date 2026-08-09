#!/usr/bin/env python3
"""
Automated Stage 5 Packager & Reference Generator.
Packages Art Style, Color Palette, and Anchors for any video project.
"""
import argparse
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROD_DIR = BASE_DIR / "production"


def generate_stage5_pack(project_name: str, title: str, theme_desc: str, character_desc: str, threat_desc: str, palette: dict):
    project_dir = PROD_DIR / project_name
    assets_dir = project_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    ref_doc = project_dir / "STAGE_5_ASSET_REFERENCE.md"
    content = f"""# Stage 5: Reference Asset Pack & Art Direction

**Project**: {title} (`{project_name}`)  
**Status**: Frozen & Locked for Shot Generation (Stage 6)

---

## 1. Visual Art Direction: 3D Stylized Vinyl Figurine Style

To eliminate policy strikes (Meta/YouTube AI Impersonation rules) and maintain 100% character consistency across all shots without anatomical warping, the visual art style is locked into **3D Stylized Pop-Sci Animation Style**.

### 🎨 Color Palette & Thematic Lighting

| Semantic Role | Color Name | Hex Code | Usage |
| :--- | :--- | :--- | :--- |
| **Primary Environment** | Primary Background | `{palette.get('primary_bg', '#040d1a')}` | Deep background atmosphere |
| **Midtone / Surface** | Midtone Surface | `{palette.get('midtone', '#0077b6')}` | Terrain / Swells / Structures |
| **Character Accent** | Safety Highlight | `{palette.get('accent', '#ff6b35')}` | Character suit / Key objects |
| **Scientific HUD** | Science Cyan | `{palette.get('hud', '#00f5d4')}` | Radar, coordinates, bio-metrics |
| **Medical / Crisis Alert** | Bio Crimson | `{palette.get('alert', '#ff0054')}` | Countdown timers, vital alarms |

---

## 2. Frozen Master Anchor Assets

### Anchor 1: Character Model ("Thằng Cốt")
* **Asset Location**: `assets/character_friend_anchor.jpg`
* **Description**: {character_desc}
* **Positive Prompt Anchor**:
  ```text
  3D stylized vinyl figurine character, {character_desc}, Pixar animation style, tactile smooth matte vinyl texture, expressive comic face, consistent character model, volumetric lighting
  ```
* **Negative Prompt Anchor**:
  ```text
  photorealistic human, realistic photo, uncanny valley, extra limbs, 6 fingers, deformed anatomy, gore, real blood, low quality, blurry
  ```

### Anchor 2: Threat / Antagonist Entity
* **Asset Location**: `assets/threat_entity_anchor.jpg`
* **Description**: {threat_desc}
* **Positive Prompt Anchor**:
  ```text
  3D stylized {threat_desc}, science documentary animation asset, Pixar stylized realism, dramatic lighting, highly detailed surface texture
  ```

### Anchor 3: Extreme Environment
* **Asset Location**: `assets/environment_anchor.jpg`
* **Description**: {theme_desc}

---

## 3. Shot Generation Prompt Schema for Stage 6

Every shot prompt generated in Stage 6 MUST follow this deterministic 4-part structure:

```text
[SUBJECT ANCHOR] + [SPECIFIC ACTION FROM SHOT JSON] + [CAMERA MOTION & FRAMING] + [STYLE & LIGHTING RULES]
```
"""
    ref_doc.write_text(content, encoding="utf-8")
    print(f"[+] Successfully generated Stage 5 Reference Guide: {ref_doc}")

    # Update project STATE.md if it exists
    state_file = project_dir / "STATE.md"
    if state_file.exists():
        state_text = state_file.read_text(encoding="utf-8")
        if "Current Stage: Stage 4" in state_text:
            state_text = state_text.replace("Current Stage: Stage 4 Complete -> Ready for Stage 5 (Reference Asset Pack & Prompting)", "Current Stage: Stage 5 Complete -> Ready for Stage 6 (Shot Generation & Continuity)")
            state_file.write_text(state_text, encoding="utf-8")
            print(f"[+] Updated {state_file.name} to Stage 5 Complete!")


def main():
    parser = argparse.ArgumentParser(description="Package Stage 5 for any video project.")
    parser.add_argument("--project-name", required=True, help="Folder name under production/ (e.g. volcano_friend_vi)")
    parser.add_argument("--title", required=True, help="Display project title")
    parser.add_argument("--theme", default="Extreme environmental setting", help="Environment description")
    parser.add_argument("--character", default="Funny young man with messy brown hair and round glasses", help="Character description")
    parser.add_argument("--threat", default="Extreme physical and biological environmental hazards", help="Threat description")
    parser.add_argument("--primary-bg", default="#040d1a", help="Hex color for primary background")
    parser.add_argument("--midtone", default="#0077b6", help="Hex color for midtone surface")
    parser.add_argument("--accent", default="#ff6b35", help="Hex color for character accent")
    parser.add_argument("--hud", default="#00f5d4", help="Hex color for HUD graphics")
    parser.add_argument("--alert", default="#ff0054", help="Hex color for alert graphics")
    args = parser.parse_args()

    palette = {
        "primary_bg": args.primary_bg,
        "midtone": args.midtone,
        "accent": args.accent,
        "hud": args.hud,
        "alert": args.alert,
    }

    generate_stage5_pack(
        project_name=args.project_name,
        title=args.title,
        theme_desc=args.theme,
        character_desc=args.character,
        threat_desc=args.threat,
        palette=palette
    )


if __name__ == "__main__":
    main()
