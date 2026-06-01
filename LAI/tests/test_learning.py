"""Learning system tests."""

from __future__ import annotations

import unittest

from LAI.learning.reinforcement_learning import ReinforcementLearning


class ReinforcementLearningTests(unittest.TestCase):
    def test_successful_context_builds_action_preference(self) -> None:
        learning = ReinforcementLearning()
        state = {
            "time": "day",
            "entities": [],
            "blocks": [{"type": "oak_log"}],
            "environment": "generic",
        }
        for _ in range(3):
            learning.update(
                state,
                {"type": "collect_resource"},
                {"status": "success"},
            )

        suggestions = learning.suggest_actions(state)
        self.assertIn("collect_resource", suggestions)
        self.assertGreater(suggestions["collect_resource"], 0.0)

    def test_failed_action_receives_lower_value_than_successful_action(self) -> None:
        learning = ReinforcementLearning()
        state = {"time": "night", "entities": [{"type": "zombie"}], "blocks": [], "environment": "generic"}
        learning.update(state, {"type": "engage_enemy"}, {"status": "failed"})
        learning.update(state, {"type": "retreat"}, {"status": "success"})

        snapshot = learning.snapshot()
        self.assertLess(snapshot["action_values"]["engage_enemy"], snapshot["action_values"]["retreat"])

    def test_money_gain_improves_reward_for_work(self) -> None:
        learning = ReinforcementLearning()
        state = {
            "time": "day",
            "entities": [],
            "blocks": [],
            "environment": "generic",
            "inventory": {"credits": 4},
        }
        reward = learning.update(
            state,
            {"type": "work", "mission": "daily_life"},
            {"status": "success", "money_delta": 18},
        )
        self.assertGreaterEqual(reward, 8)


if __name__ == "__main__":
    unittest.main()
