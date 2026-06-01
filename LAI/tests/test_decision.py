"""Decision engine tests."""

from __future__ import annotations

import unittest

from LAI.decision.decision_engine import DecisionEngine


class DecisionEngineTests(unittest.TestCase):
    def test_night_prefers_shelter(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={"time": "night", "entities": []},
            mission={"name": "survive_night"},
            emotions={"anger": 0.5, "regret": 0.5},
            memories=[],
            learned_preferences={},
        )
        self.assertIn(action["type"], {"go_home", "seek_shelter"})

    def test_collect_mission_prefers_resource_action(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={
                "time": "day",
                "entities": [],
                "blocks": [{"type": "oak_log", "distance": 3}],
                "inventory": {"wood": 1},
            },
            mission={"name": "collect_resources", "priority": 9},
            emotions={
                "anger": 0.4,
                "regret": 0.3,
                "curiosity": 0.8,
                "confidence": 0.6,
                "calm": 0.6,
                "focus": 0.55,
            },
            memories=[],
            learned_preferences={},
        )
        self.assertEqual(action["type"], "collect_resource")

    def test_dangerous_enemy_with_regret_prefers_retreat(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={
                "time": "night",
                "entities": [{"type": "zombie", "distance": 3, "threat": 0.9}],
                "blocks": [],
                "inventory": {},
            },
            mission={"name": "survive_night", "priority": 10},
            emotions={
                "anger": 0.45,
                "regret": 0.8,
                "curiosity": 0.4,
                "confidence": 0.3,
                "calm": 0.35,
                "focus": 0.7,
            },
            memories=[],
            learned_preferences={},
        )
        self.assertIn(action["type"], {"retreat", "seek_shelter"})

    def test_successful_memory_can_bias_pattern_reuse(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={"time": "day", "entities": [], "blocks": [], "inventory": {"wood": 4}},
            mission={"name": "explore_area", "priority": 4},
            emotions={
                "anger": 0.4,
                "regret": 0.3,
                "curiosity": 0.45,
                "confidence": 0.7,
                "calm": 0.6,
                "focus": 0.7,
            },
            memories=[
                {"action": {"type": "reuse_successful_pattern"}, "result": {"reward": 8}},
                {"action": {"type": "reuse_successful_pattern"}, "result": {"reward": 4}},
            ],
            learned_preferences={},
        )
        self.assertEqual(action["type"], "reuse_successful_pattern")

    def test_learned_preference_can_shift_action_choice(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={"time": "day", "entities": [], "blocks": [], "inventory": {"wood": 2}},
            mission={"name": "explore_area", "priority": 4},
            emotions={
                "anger": 0.4,
                "regret": 0.3,
                "curiosity": 0.5,
                "confidence": 0.5,
                "calm": 0.6,
                "focus": 0.6,
            },
            memories=[],
            learned_preferences={"craft_plan": 1.0},
        )
        self.assertEqual(action["type"], "craft_plan")

    def test_civic_pressure_can_prefer_compliance(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={
                "time": "day",
                "entities": [],
                "blocks": [],
                "inventory": {"credits": 10},
                "law_system": {"laws": [{"name": "theft"}]},
                "legal_status": {"wanted_level": 0.35},
                "opportunities": [],
            },
            mission={"name": "civic_life", "priority": 8},
            emotions={
                "anger": 0.3,
                "regret": 0.6,
                "curiosity": 0.4,
                "confidence": 0.45,
                "calm": 0.55,
                "focus": 0.6,
            },
            memories=[],
            learned_preferences={},
            social_model={"norm_pressure": 0.8},
        )
        self.assertIn(action["type"], {"comply_with_law", "report_truth", "work"})


if __name__ == "__main__":
    unittest.main()
