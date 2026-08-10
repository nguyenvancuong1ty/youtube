import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


PIPELINE_DIR = Path(__file__).resolve().parents[1]
COMPILER_PATH = PIPELINE_DIR / "agents" / "3_scene_dsl_compiler.py"
SPEC = importlib.util.spec_from_file_location("scene_dsl_compiler", COMPILER_PATH)
COMPILER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPILER)


PLAN = {
    "visual_plan_version": "1.0",
    "beats": [{
        "beat_id": "BEAT_001",
        "source_shot_ids": ["SHOT_001"],
        "timeline": {"start": 0.0, "end": 8.0},
        "narration_summary": "A submarine descends through a vast ocean.",
        "viewer_takeaway": "The depth is immense.",
        "visual_concept": "Show extreme ocean depth through a human-scale reference.",
        "visual_type": "spatial_reveal",
        "environment": "deep_ocean",
        "subjects": [{"asset": "submarine", "role": "primary", "purpose": "scale reference"}],
        "visual_strategy": "A descending vessel makes the unseen depth legible.",
        "graphics": [{"type": "distance_marker", "content": "11 km", "purpose": "label the depth"}],
        "continuity_note": ""
    }]
}

DIRECTIONS = {
    "shot_direction_version": "1.0",
    "shots": [{
        "shot_id": "SHOT_001",
        "beat_id": "BEAT_001",
        "timeline": {"start": 0.0, "end": 8.0},
        "visual": {
            "concept": "Show extreme ocean depth through a human-scale reference.",
            "environment": "deep_ocean",
            "subjects": [{"asset": "submarine", "role": "primary", "purpose": "scale reference"}]
        },
        "camera": {
            "shot": "wide", "composition": "vertical_reveal", "movement": "slow_descend",
            "focus": "submarine", "pace": "slow", "emphasis": "scale"
        },
        "animation": [{"actor": "submarine", "action": "descend", "timing": "continuous", "intensity": "subtle"}],
        "graphics": [{"type": "distance_marker", "content": "11 km", "purpose": "label the depth", "timing": "closing"}],
        "transition": "cut"
    }]
}


class SemanticSceneDslTests(unittest.TestCase):
    def test_compiler_writes_semantic_scene_without_engine_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_path = root / "plan.json"
            directions_path = root / "directions.json"
            out = root / "scenes"
            plan_path.write_text(json.dumps(PLAN), encoding="utf-8")
            directions_path.write_text(json.dumps(DIRECTIONS), encoding="utf-8")
            files = COMPILER.compile_all(plan_path, directions_path, out)
            scene = json.loads(files[0].read_text(encoding="utf-8"))

        self.assertEqual(scene["schema_version"], "2.0")
        self.assertEqual(scene["timeline"]["duration"], 8.0)
        self.assertEqual(scene["camera"]["movement"], "slow_descend")
        serialized = json.dumps(scene)
        self.assertNotIn("keyframes", serialized)
        self.assertNotIn('"fov"', serialized)
        self.assertNotIn('"position"', serialized)

    def test_schema_rejects_renderer_parameters(self):
        scene = COMPILER.compile_direction(DIRECTIONS["shots"][0], {"BEAT_001": PLAN["beats"][0]})
        scene["camera"]["fov"] = 52
        with self.assertRaises(Exception):
            COMPILER.validate_scene(scene)

    def test_compiler_rejects_uncovered_visual_beat(self):
        directions = json.loads(json.dumps(DIRECTIONS))
        directions["shots"][0]["timeline"]["end"] = 7.5
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_path = root / "plan.json"
            directions_path = root / "directions.json"
            plan_path.write_text(json.dumps(PLAN), encoding="utf-8")
            directions_path.write_text(json.dumps(directions), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected 8.0s"):
                COMPILER.compile_all(plan_path, directions_path, root / "scenes")


if __name__ == "__main__":
    unittest.main()
