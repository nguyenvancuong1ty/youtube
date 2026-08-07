# Industrial Atlas — Art Bible v1

## Intent

An editorial, illustrated industrial atlas. It should feel assembled from
printed paper, ink and simple moving objects—not a cinematic AI movie and not
a pile of 3D stickers.

## Visual rules

- **Base material:** warm off-white recycled paper with faint blue-grey map/blueprint marks.
- **Ink:** near-black/navy outlines, imperfect letterpress texture, restrained halftone dots.
- **Accent colors:** furnace orange `#D86A36`, oxidised teal `#487C82`, brass `#B9904B`, rust `#9B513A`.
- **Shape language:** simplified silhouettes, no photorealistic reflections, no depth-of-field blur, no cinematic smoke.
- **Perspective:** flat side/elevation or mild isometric only. Every asset uses the same 3/4 elevation and a thin navy keyline.
- **Shadows:** one soft printed offset shadow, down-right, desaturated navy at ~20% opacity. No grounded photorealistic shadows.
- **Text/data:** never ask the image model to generate them. Add only as vector layers.

## Scene grammar

1. One paper plate per scene.
2. Two to four cutouts share its paper, outline, palette and fixed light direction.
3. Camera moves across paper layers: background 1×, objects 2×, foreground 3×.
4. New token enters only when a voice phrase introduces it.

## Prompt anchor

Use this phrase in every scene and cutout prompt:

> flat editorial industrial atlas illustration, screen-printed paper collage, restrained halftone, thin navy ink outlines, warm off-white paper, muted teal, brass and furnace-orange palette, mild isometric elevation, soft printed offset shadow

## Explicit exclusions

No photorealism, 3D product-render lighting, film-grain cinematography,
volumetric smoke, glossy metal, AI-generated labels, logos or watermarks.
