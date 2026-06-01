"""Enhancement integration tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.learning.reinforcement_learning import ReinforcementLearning
from LAI.missions.mission_manager import MissionManager
from LAI.perception.environment_reader import EnvironmentReader
from LAI.planning.strategic_planner import StrategicPlanner
from LAI.tests import workspace_temp_path


class EnhancementIntegrationTests(unittest.TestCase):
    def test_strategy_environment_mode_is_supported(self) -> None:
        temp_dir = workspace_temp_path()
        reader = EnvironmentReader(Settings(project_root=Path(temp_dir), environment_mode="strategy"))
        state = reader.read()
        self.assertEqual(state["environment"], "strategy")
        self.assertIn("threat_level", state)

    def test_curiosity_bonus_applies_to_new_context(self) -> None:
        learning = ReinforcementLearning()
        result = {"status": "success"}
        learning.update(
            {"time": "day", "entities": [], "blocks": [], "environment": "strategy"},
            {"type": "explore"},
            result,
        )
        self.assertIn("curiosity_bonus", result)
        self.assertGreater(learning.snapshot()["curiosity_level"], 0.5)

    def test_planner_returns_best_sequence(self) -> None:
        planner = StrategicPlanner()
        plan = planner.build_plan(
            {"inventory": {"wood": 1}, "entities": [], "status": "idle"},
            {"name": "collect_resources"},
            [{"type": "collect_resource"}, {"type": "explore"}],
        )
        self.assertIn("best_sequence", plan)
        self.assertGreaterEqual(len(plan["best_sequence"]), 1)

    def test_mission_manager_exposes_chain(self) -> None:
        manager = MissionManager()
        mission = manager.get_current_mission(
            state={"time": "day", "blocks": [{"type": "oak_log"}], "entities": [], "items": []},
            emotions={"curiosity": 0.7, "focus": 0.5},
            memory_stats={"long_term": 2},
        )
        self.assertIn("chain", mission)

    def test_mission_manager_can_choose_civic_life(self) -> None:
        manager = MissionManager()
        mission = manager.get_current_mission(
            state={
                "time": "day",
                "entities": [],
                "items": [],
                "law_system": {"laws": [{"name": "theft"}]},
                "citizens": [{"name": "Dain"}],
                "legal_status": {"wanted_level": 0.4},
                "opportunities": [],
            },
            emotions={"curiosity": 0.5, "focus": 0.6},
            memory_stats={"long_term": 2},
            body_state={"pain": 0.1, "strain": 0.2},
            social_model={"social_opportunity": 0.6},
        )
        self.assertEqual(mission["name"], "civic_life")

    def test_agent_snapshot_contains_enhancement_sections(self) -> None:
        temp_dir = workspace_temp_path()
        agent = LAIAgent(Settings(project_root=Path(temp_dir)))
        snapshot = agent.snapshot()
        self.assertIn("learning", snapshot)
        self.assertIn("self_improvement", snapshot)
        self.assertIn("body_state", snapshot)
        self.assertIn("social_norms", snapshot)
        self.assertIn("life_narrative", snapshot)


if __name__ == "__main__":
    unittest.main()
