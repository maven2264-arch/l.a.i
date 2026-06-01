"""Emotion engine tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.emotion.emotion_engine import EmotionEngine
from LAI.tests import workspace_temp_path


class EmotionEngineTests(unittest.TestCase):
    def test_entities_and_failure_raise_anger_and_regret(self) -> None:
        engine = EmotionEngine(0.5)
        snapshot = engine.update(
            state={"entities": [{"type": "zombie"}], "time": "night", "items": [], "status": "moving"},
            result={"status": "failed", "reward": -10},
            memory_feedback={"repeated_failures": 2, "repeated_successes": 0},
        )
        self.assertGreater(snapshot["emotions"]["anger"], 0.5)
        self.assertGreater(snapshot["emotions"]["regret"], 0.5)
        self.assertIn(snapshot["dominant_state"], {"anger dominant", "regret dominant", "calm mixed emotions"})

    def test_success_and_discovery_increase_confidence_and_curiosity(self) -> None:
        engine = EmotionEngine(0.5)
        snapshot = engine.update(
            state={
                "entities": [],
                "people": [{"name": "Mira"}],
                "time": "day",
                "items": [{"type": "torch"}],
                "status": "exploring",
                "novelty_score": 0.8,
            },
            result={"status": "success", "reward": 5},
            memory_feedback={"repeated_failures": 0, "repeated_successes": 2},
        )
        self.assertGreater(snapshot["emotions"]["confidence"], 0.5)
        self.assertGreater(snapshot["emotions"]["curiosity"], 0.5)
        self.assertGreater(snapshot["personality_traits"]["curious"], 0.5)
        self.assertTrue(snapshot["top_feelings"])
        self.assertIn("warmth", snapshot["emotion_groups"])

    def test_emotion_engine_exposes_richer_feelings(self) -> None:
        engine = EmotionEngine(0.5)
        snapshot = engine.update(
            state={
                "entities": [{"type": "zombie", "hostility": 0.9}],
                "people": [],
                "time": "night",
                "items": [{"type": "artifact"}],
                "status": "idle",
                "weather": "storm",
                "threat_level": 0.9,
                "novelty_score": 0.7,
            },
            result={"status": "failed", "reward": -4},
            memory_feedback={"repeated_failures": 1, "repeated_successes": 0},
        )
        self.assertIn("fear", snapshot["emotions"])
        self.assertIn("love", snapshot["emotions"])
        self.assertGreater(snapshot["emotions"]["fear"], 0.5)
        self.assertGreater(snapshot["emotions"]["sadness"], 0.5)
        self.assertIsInstance(snapshot["top_feelings"], list)
        self.assertGreater(snapshot["emotional_pressure"], 0.0)
        self.assertIn("emotion_combinations", snapshot)
        self.assertIn("dynamic_emotion_combinations", snapshot)
        self.assertIsInstance(snapshot["dynamic_emotion_combinations"], dict)

    def test_emotion_engine_dynamic_combinations(self) -> None:
        engine = EmotionEngine(0.5)
        snapshot = engine.update(
            state={
                "entities": [{"type": "npc", "hostility": 0.1}],
                "people": [{"name": "Mira"}],
                "time": "day",
                "items": [{"type": "artifact"}],
                "status": "studying",
                "novelty_score": 0.9,
                "weather": "clear",
                "threat_level": 0.1,
            },
            result={"status": "success", "reward": 6},
            memory_feedback={"repeated_failures": 0, "repeated_successes": 2},
        )
        self.assertTrue(snapshot["dynamic_emotion_combinations"])
        self.assertGreaterEqual(len(snapshot["dynamic_emotion_combinations"]), 1)
        self.assertIn("emotion_combinations", snapshot)

    def test_emotion_state_persists_personality_traits(self) -> None:
        engine = EmotionEngine(0.5)
        engine.update(
            state={"entities": [], "time": "day", "items": [], "status": "idle"},
            result={"status": "success", "reward": 3},
            memory_feedback={"repeated_failures": 0, "repeated_successes": 1},
        )
        temp_dir = workspace_temp_path()
        path = Path(temp_dir) / "personality.json"
        engine.save(path)

        reloaded = EmotionEngine(0.5)
        reloaded.load(path)
        self.assertEqual(
            reloaded.snapshot()["personality_traits"]["strategic"],
            engine.snapshot()["personality_traits"]["strategic"],
        )


if __name__ == "__main__":
    unittest.main()
