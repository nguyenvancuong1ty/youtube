# Shot 001 — 2.5D Scene Pack (audio-locked V6)

All timings use `narration_vi_30s_phrase_anchors.json`. A “move” is a new
visual event; it does not imply a new generated background.

| Scene | Time | Voice meaning | Planes and cutouts | 2.5D choreography |
|---|---:|---|---|---|
| S01 | 0.00–3.52 | Steel was expensive; towers were only a dream | city background; `tower_frame`; vector price card | City drifts 1%; tower rises in foreground 2.5× faster than background. |
| S02 | 3.52–6.80 | 19th century; each ton demanded time | coal background; `steel_ingot`; workers | Coal/ingot slide in opposite directions; worker enters last. |
| S03 | 6.80–8.03 | Coal and labour | old-workflow background; workers; vector timeline | Worker foreground pans; timeline extends across middle plane. |
| S04 | 8.03–9.50 | Bessemer appears | steelworks background; existing converter cutout | Converter enters from right while background only pushes 3%. |
| S05 | 9.50–12.01 | Molten iron into vessel | molten-pour background; existing converter cutout | Converter holds midground; camera pans toward orange pour. |
| S06 | 12.01–14.39 | Air blown from the bottom | cutaway background; vector air columns | Cyan columns rise from bottom at three depth speeds. |
| S07 | 14.39–16.75 | Oxygen burns impurities; heat rises | cutaway background; vector particles/heat bar | Orange particles exit foreground; warm meter grows. |
| S08 | 16.75–19.68 | Hours become minutes | clock background; vector clock hand | Clock hand sweeps; long gold bar collapses into short cyan bar. |
| S09 | 19.68–24.53 | Rails, bridges, building frames | world background; `bridge_truss`; rails/vector skyline | Rail draws left→right, truss lands, frame bars grow. |
| S10 | 24.53–30.24 | Furnace changed the world; cities rise | steelworks→world background; `tower_frame`; worker group | Converter holds briefly, then foreground city bars climb at 3× background speed. |

## Depth and motion contract

| Plane | Scale / speed | Use |
|---|---|---|
| Background | 1.00× / 1× | Generated wide scene; slow 3–6% push only. |
| Midground | 1.05–1.15× / 1.6× | Machine, bridge, furnace. |
| Foreground | 1.20–1.45× / 2.5–3× | Worker, coal, tower frame, ingot. |
| Data layer | Screen space | Labels, arrows, timelines and facts; deterministic vector only. |

Do not use AI-generated text, arrows, measured diagrams or historical claims as a visual source. Those remain vector/text layers after fact checking.
