"""Memory tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.memory.memory_store import MemoryStore
from LAI.tests import workspace_temp_path


class MemoryStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = workspace_temp_path()
        self.settings = Settings(project_root=Path(self.temp_dir))
        self.store = MemoryStore(self.settings)

    def test_memory_persists_to_disk(self) -> None:
        event = {"state": {"time": "day"}, "result": {"reward": 5}, "emotion": {"calm": 0.6}}
        self.store.store_event(event)
        self.store.save()

        reloaded = MemoryStore(self.settings)
        reloaded.load()
        self.assertEqual(reloaded.stats()["short_term"], 1)
        self.assertEqual(reloaded.stats()["long_term"], 1)

    def test_significant_event_gets_salience_and_associations(self) -> None:
        seed_event = {
            "time": 1,
            "state": {"time": "night", "entities": [{"type": "zombie"}], "inventory": {"wood": 1}},
            "action": {"type": "run"},
            "result": {"status": "success", "reward": 5},
            "emotion": {"anger": 0.8, "calm": 0.3},
        }
        follow_event = {
            "time": 2,
            "state": {"time": "night", "entities": [{"type": "skeleton"}], "inventory": {"wood": 1}},
            "action": {"type": "hide"},
            "result": {"status": "success", "reward": 2},
            "emotion": {"anger": 0.7, "calm": 0.4},
        }
        self.store.store_event(seed_event)
        self.store.store_event(follow_event)

        latest = self.store.short_term.snapshot()[-1]
        self.assertGreaterEqual(latest["salience"], 0.6)
        self.assertGreaterEqual(len(latest["associations"]), 1)
        self.assertIn("autobiographical_summary", latest)

    def test_short_term_overflow_promotes_event_to_long_term(self) -> None:
        settings = Settings(project_root=Path(self.temp_dir), max_short_term_memories=2)
        store = MemoryStore(settings)

        for index in range(3):
            store.store_event(
                {
                    "time": index,
                    "state": {"time": "day", "entities": [], "inventory": {"wood": index}},
                    "action": {"type": "explore"},
                    "result": {"status": "success", "reward": 0},
                    "emotion": {"curiosity": 0.51},
                }
            )

        self.assertEqual(store.stats()["short_term"], 2)
        self.assertGreaterEqual(store.stats()["long_term"], 1)

    def test_recognition_uses_time_and_emotion_context(self) -> None:
        day_calm = {
            "time": 10,
            "state": {"time": "day", "day_phase": "daytime", "entities": [], "inventory": {"wood": 1}},
            "action": {"type": "work"},
            "result": {"status": "success", "reward": 4},
            "emotion": {"calm": 0.9, "boredom": 0.3},
            "emotional_context": {"top_feelings": ["calm", "focus"]},
        }
        night_fear = {
            "time": 20,
            "state": {"time": "night", "day_phase": "nighttime", "entities": [], "inventory": {"wood": 1}},
            "action": {"type": "seek_shelter"},
            "result": {"status": "success", "reward": 4},
            "emotion": {"fear": 0.9, "calm": 0.2},
            "emotional_context": {"top_feelings": ["fear", "focus"]},
        }
        self.store.store_event(day_calm)
        self.store.store_event(night_fear)

        recognition = self.store.recognize_patterns(
            {"time": "night", "day_phase": "nighttime", "entities": [], "inventory": {"wood": 2}},
            current_emotions={"fear": 0.88, "calm": 0.25},
            limit=2,
        )
        self.assertEqual(recognition["recognized_dominant_action"], "seek_shelter")
        self.assertGreaterEqual(recognition["time_context_matches"], 1)
        self.assertIn("related_memories", recognition)


if __name__ == "__main__":
    unittest.main()
