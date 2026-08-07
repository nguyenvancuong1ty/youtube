#!/usr/bin/env python3
"""Generate the reusable Industrial Atlas cutout pack through the project CLI."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "prototype_vi_shot_001"
REFERENCE = PROJECT / "art_direction" / "master_bessemer_atlas_v1.png"
ASSETS = PROJECT / "atlas_assets"

STYLE = (
    "Use the supplied master only as a style reference: match its warm off-white printed paper, "
    "thin navy ink outlines, muted teal, brass and furnace-orange palette, mild isometric elevation "
    "and soft printed offset shadow. Flat editorial industrial atlas, screen-printed paper collage. "
)
CHROMA = (
    " Scene/backdrop: perfectly flat solid #00ff00 chroma-key background only. "
    "Composition: isolated object fully visible, centered, generous padding, crisp hard edges. "
    "No text, labels, logos, watermarks, cast shadow, floor, photorealism, cinematic lighting, 3D rendering, or green in the subject."
)
ASSET_PROMPTS = [
    ("tower_frame", "an unfinished iron-frame skyscraper module, 1890s American construction, compact readable three-quarter elevation"),
    ("coal_pile", "a compact pile of rough coal chunks, a few brass/rust paper accents, simple material token"),
    ("steel_ingot", "one heavy unmarked rectangular steel ingot, blue-grey metal simplified into a bold printed object"),
    ("worker", "one 19th century steel worker in work clothes holding a long tool, full figure, simple readable pose"),
    ("converter", "a simplified Bessemer converter vessel on a stand, three-quarter elevation, no cutaway"),
    ("ladle", "a metal ladle containing molten orange iron, isolated intact vessel with no spilling liquid"),
    ("bridge_truss", "a short riveted iron railway bridge truss section, side elevation, triangular structure"),
    ("rail_cart", "a small 19th century industrial rail cart loaded with dark coal, three-quarter elevation"),
    ("factory_stack", "two short 19th century brick factory smokestacks, no smoke, strong simple silhouette"),
    ("city_block", "a compact group of three early brick-and-steel city buildings, simplified skyline module"),
]


def main() -> None:
    if not REFERENCE.exists():
        sys.exit(f"Missing master style reference: {REFERENCE}")
    generator = ROOT / "generate_flux_asset.py"
    for index, (name, subject) in enumerate(ASSET_PROMPTS, start=1):
        output = ASSETS / f"{name}_chroma_source.png"
        if output.exists():
            print(f"Skipping existing {output}")
            continue
        prompt = STYLE + "Primary request: " + subject + "." + CHROMA
        command = [
            sys.executable, str(generator), "--reference", str(REFERENCE), "--output", str(output),
            "--aspect-ratio", "1:1", "--seed", str(7300 + index), "--prompt", prompt,
        ]
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
