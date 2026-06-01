"""Reflection system tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.memory.memory_store import MemoryStore
from LAI.reflection.dream_cycle import DreamCycle
from LAI.tests import workspace_temp_path


class ReflectionTests(unittest.TestCase):
    def test_reflection_produces_insights_and_strategy_shift(self) -> None:
        temp_dir = workspace_temp_path()
        store = MemoryStore(Settings(project_root=Path(temp_dir)))
        store.store_event(
            {
                "time": 1,
                "state": {"time": "night", "entities": [{"type": "zombie"}]},
                "mission": {"name": "survive_night"},
                "action": {"type": "retreat"},
                "result": {"status": "success", "reward": 8},
                "emotion": {"anger": 0.7, "focus": 0.8},
            }
        )
        store.store_event(
            {
                "time": 2,
                "state": {"time": "night", "entities": [{"type": "zombie"}]},
                "mission": {"name": "survive_night"},
                "action": {"type": "retreat"},
                "result": {"status": "success", "reward": 6},
                "emotion": {"anger": 0.6, "focus": 0.75},
            }
        )

        reflection = DreamCycle().reflect(store)
        self.assertIn("analysis", reflection)
        self.assertIn("insights", reflection)
        self.assertEqual(reflection["strategy_shift"]["focus"], "reinforce_success")
        self.assertTrue(reflection["idea_seed"])


if __name__ == "__main__":
    unittest.main()
