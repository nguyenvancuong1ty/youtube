# Semantic 3D production architecture

```text
SCRIPT + TIMELINE
        |
        v
  Visual Planner       what the audience should see
        |
        v
   Shot Director       how that idea is observed and staged
        |
        v
 Scene DSL v2 JSON     portable semantic intent
        |
   +----+----+
   v         v
Blender    Unity       renderer-owned spatial/technical resolution
   |         |
   +----+----+
        v
       MP4
```

`scene_dsl.schema.json` is deliberately free of transforms, camera keyframes,
FOV, lens values, physics numbers, lighting values, and simulation settings.
Those fields are implementation details owned by each renderer.

The planner may combine adjacent narration into a continuous visual beat or
split a dense idea into several shots. There is no sentence-to-shot rule and no
fixed visual-change interval. `camera.movement: static` and `pace: still` are
first-class choices when the narration benefits from stillness.
