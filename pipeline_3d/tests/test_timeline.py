import json
import tempfile
import unittest
from pathlib import Path

from engine.schemas.timeline import TimelineValidationError, load_timeline
from engine.shot_grammar.actions import ACTIONS
from engine.shot_grammar.cameras import CAMERA_PRESETS, CAMERA_PRESET_SPECS
from engine.shot_grammar.effects import EFFECTS, ENVIRONMENTS


class TimelineSchemaTests(unittest.TestCase):
    def write_timeline(self, data: dict) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "timeline.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def valid_data(self) -> dict:
        return {
            "project": "test", "fps": 30, "resolution": [576, 1024],
            "shots": [{
                "id": "shot_001", "start": 0.0, "end": 3.0, "environment": "OPEN_OCEAN",
                "camera": {"preset": "ESTABLISHING_WIDE"},
                "subjects": [{"id": "hero", "asset_id": "human", "role": "character", "action": "IDLE"}],
                "effects": ["FOG"],
            }],
        }

    def test_loads_valid_timeline(self) -> None:
        timeline = load_timeline(self.write_timeline(self.valid_data()))
        self.assertEqual(timeline.project, "test")
        self.assertEqual(timeline.shots[0].duration, 3.0)
        self.assertIsNone(timeline.shots[0].camera.movement)

    def test_explicit_static_camera_overrides_a_dynamic_preset(self) -> None:
        data = self.valid_data()
        data["shots"][0]["camera"] = {"preset": "DOLLY_IN", "movement": "STATIC"}
        timeline = load_timeline(self.write_timeline(data))
        self.assertEqual(timeline.shots[0].camera.movement, "STATIC")

    def test_rejects_unknown_camera(self) -> None:
        data = self.valid_data()
        data["shots"][0]["camera"]["preset"] = "FREEHAND"
        with self.assertRaises(TimelineValidationError):
            load_timeline(self.write_timeline(data))

    def test_rejects_overlapping_shots(self) -> None:
        data = self.valid_data()
        data["shots"].append({**data["shots"][0], "id": "shot_002", "start": 2.0, "end": 4.0})
        with self.assertRaises(TimelineValidationError):
            load_timeline(self.write_timeline(data))

    def test_every_camera_preset_has_a_realization(self) -> None:
        self.assertEqual(CAMERA_PRESETS, frozenset(CAMERA_PRESET_SPECS))
        for specification in CAMERA_PRESET_SPECS.values():
            self.assertGreater(specification.lens, 0)

    def test_every_grammar_choice_is_valid_in_a_timeline(self) -> None:
        data = self.valid_data()
        for camera in CAMERA_PRESETS:
            data["shots"][0]["camera"]["preset"] = camera
            load_timeline(self.write_timeline(data))
        for action in ACTIONS:
            data["shots"][0]["subjects"][0]["action"] = action
            load_timeline(self.write_timeline(data))
        for environment in ENVIRONMENTS:
            data["shots"][0]["environment"] = environment
            load_timeline(self.write_timeline(data))
        for effect in EFFECTS:
            data["shots"][0]["effects"] = [effect]
            load_timeline(self.write_timeline(data))


if __name__ == "__main__":
    unittest.main()
