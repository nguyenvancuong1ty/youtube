"""Environment and procedural FX grammar for deterministic Blender scenes."""

EFFECTS = frozenset({
    "DUST", "SMOKE", "WATER_SPLASH", "BLOOD", "EXPLOSION", "DEBRIS", "FOG",
    "RAIN", "SNOW", "LIGHTNING", "SPARKS", "FIRE", "EMBERS", "BUBBLES",
    "CAUSTICS", "VIGNETTE",
})

ENVIRONMENTS = frozenset({
    "OPEN_OCEAN", "STORM_OCEAN", "COAST", "BEACH", "DESERT", "MOUNTAIN",
    "FOREST", "CITY", "INTERIOR", "INDUSTRIAL", "SPACE", "UNDERWATER", "VOID",
})
