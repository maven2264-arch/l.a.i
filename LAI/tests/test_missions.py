"""Mission manager tests."""

from __future__ import annotations

import unittest

from LAI.missions.mission_manager import MissionManager


class MissionManagerTests(unittest.TestCase):
    def test_low_energy_prefers_rest_and_dream(self) -> None:
        manager = MissionManager()
        manager.needs["energy"] = 0.2
        mission = manager.get_current_mission(
            state={"time": "day", "entities": [], "items": [], "blocks": []},
            emotions={"fatigue": 0.8, "curiosity": 0.4, "regret": 0.4},
            memory_stats={"long_term": 0},
        )
        self.assertEqual(mission["name"], "rest_and_dream")

    def test_social_pressure_can_trigger_expression_mission(self) -> None:
        manager = MissionManager()
        manager.needs["social"] = 0.7
        mission = manager.get_current_mission(
            state={"time": "day", "entities": [], "items": [], "blocks": []},
            emotions={"anger": 0.4, "curiosity": 0.5, "fatigue": 0.4},
            memory_stats={"long_term": 5},
        )
        self.assertEqual(mission["name"], "social_contact")

    def test_focused_calm_state_can_trigger_creative_thinking(self) -> None:
        manager = MissionManager()
        manager.needs["ambition"] = 0.4
        mission = manager.get_current_mission(
            state={"time": "day", "entities": [], "items": [], "blocks": []},
            emotions={"focus": 0.8, "calm": 0.75, "curiosity": 0.5, "fatigue": 0.2},
            memory_stats={"long_term": 1},
        )
        self.assertEqual(mission["name"], "creative_thinking")

    def test_high_knowledge_thirst_prefers_self_development(self) -> None:
        manager = MissionManager()
        manager.needs["ambition"] = 0.2
        mission = manager.get_current_mission(
            state={"time": "night", "entities": [], "items": [], "blocks": []},
            emotions={"curiosity": 0.85, "focus": 0.2, "fatigue": 0.2},
            memory_stats={"long_term": 2},
            self_model={"knowledge_thirst": 0.75},
        )
        self.assertEqual(mission["name"], "self_development")


if __name__ == "__main__":
    unittest.main()
