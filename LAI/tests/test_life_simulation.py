"""Broader life-situation tests for LAI."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.decision.decision_engine import DecisionEngine
from LAI.environment.game_bridge import GameBridge
from LAI.missions.mission_manager import MissionManager
from LAI.tests import workspace_temp_path


class LifeSimulationTests(unittest.TestCase):
    def test_hunger_and_strain_push_self_care(self) -> None:
        manager = MissionManager()
        mission = manager.get_current_mission(
            state={
                "time": "day",
                "entities": [],
                "items": [],
                "blocks": [],
                "daily_needs": {"hunger": 0.88, "thirst": 0.72, "social": 0.4},
            },
            emotions={"fatigue": 0.62, "curiosity": 0.3, "regret": 0.3},
            memory_stats={"long_term": 2},
            body_state={"pain": 0.46, "strain": 0.74, "social_need": 0.4},
        )
        self.assertEqual(mission["name"], "self_care")

    def test_loneliness_and_people_push_social_contact(self) -> None:
        manager = MissionManager()
        mission = manager.get_current_mission(
            state={"time": "day", "entities": [], "items": [], "blocks": [], "people": [{"name": "Sam"}]},
            emotions={"loneliness": 0.83, "curiosity": 0.52, "fatigue": 0.35},
            memory_stats={"long_term": 4},
            social_model={"social_opportunity": 0.82},
            body_state={"pain": 0.1, "strain": 0.2, "social_need": 0.72},
        )
        self.assertEqual(mission["name"], "social_contact")

    def test_boredom_can_push_creativity(self) -> None:
        manager = MissionManager()
        mission = manager.get_current_mission(
            state={"time": "day", "entities": [], "items": [], "blocks": []},
            emotions={"boredom": 0.84, "curiosity": 0.66, "fatigue": 0.22},
            memory_stats={"long_term": 1},
            body_state={"pain": 0.1, "strain": 0.2, "social_need": 0.2},
        )
        self.assertEqual(mission["name"], "creative_thinking")

    def test_low_money_daily_life_prefers_work_or_trade(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={
                "time": "day",
                "entities": [],
                "blocks": [],
                "inventory": {"credits": 2},
                "activities": ["work", "study", "trade", "eat", "drink"],
                "daily_needs": {"hunger": 0.4, "thirst": 0.4, "comfort": 0.5},
                "people": [{"name": "Nora", "role": "trader", "distance": 4, "mood": "busy", "sociability": 0.7}],
                "law_system": {"laws": [{"name": "theft"}]},
                "legal_status": {"wanted_level": 0.0},
            },
            mission={"name": "daily_life", "priority": 8},
            emotions={
                "anger": 0.3,
                "regret": 0.4,
                "curiosity": 0.4,
                "confidence": 0.45,
                "calm": 0.55,
                "focus": 0.65,
                "loneliness": 0.45,
                "boredom": 0.4,
            },
            memories=[],
            learned_preferences={},
            body_state={"pain": 0.1, "strain": 0.2},
            social_model={"norm_pressure": 0.5, "social_opportunity": 0.6},
        )
        self.assertIn(action["type"], {"work", "trade", "study", "socialize"})

    def test_night_danger_prefers_safety(self) -> None:
        engine = DecisionEngine()
        action = engine.choose_action(
            state={
                "time": "night",
                "environment": "generic",
                "entities": [{"type": "attacker", "distance": 2, "threat": 0.95}],
                "blocks": [],
                "inventory": {"credits": 18},
            },
            mission={"name": "survive_night", "priority": 10},
            emotions={
                "anger": 0.35,
                "regret": 0.82,
                "curiosity": 0.2,
                "confidence": 0.2,
                "calm": 0.25,
                "focus": 0.78,
                "loneliness": 0.4,
                "boredom": 0.1,
            },
            memories=[],
            learned_preferences={},
            body_state={"pain": 0.3, "strain": 0.5},
            social_model={"norm_pressure": 0.2},
        )
        self.assertIn(action["type"], {"retreat", "go_home", "seek_shelter"})

    def test_illegal_advantage_changes_legal_status(self) -> None:
        temp_dir = workspace_temp_path()
        bridge = GameBridge(settings=Settings(project_root=Path(temp_dir), environment_mode="generic"))
        result = bridge.execute({"type": "take_illegal_advantage", "mission": "seek_advantage"})
        self.assertIn("legal_status", result["world_state"])
        self.assertGreaterEqual(result["world_state"]["legal_status"]["wanted_level"], 0.0)
        self.assertIn("money_delta", result)

    def test_working_improves_money_in_life_simulation(self) -> None:
        temp_dir = workspace_temp_path()
        bridge = GameBridge(settings=Settings(project_root=Path(temp_dir), environment_mode="generic"))
        before = bridge.generic_adapter.read_state()["inventory"]["credits"]
        result = bridge.execute({"type": "work", "mission": "daily_life"})
        after = result["world_state"]["inventory"]["credits"]
        self.assertGreater(after, before)
        self.assertGreater(result["money_delta"], 0)

    def test_agent_full_cycle_stays_stable_and_logs_access(self) -> None:
        temp_dir = workspace_temp_path()
        agent = LAIAgent(settings=Settings(project_root=Path(temp_dir), monitor_port=0))
        result = agent.run_cycle()
        snapshot = agent.snapshot()
        self.assertIn("action", result)
        self.assertTrue(snapshot["runtime_ready"])
        self.assertIn("access_log", snapshot)
        self.assertGreaterEqual(len(snapshot["access_log"]), 2)
        self.assertIn("seen_view", snapshot)

    def test_agent_full_cycle_exposes_creative_zone_for_problem_solving(self) -> None:
        temp_dir = workspace_temp_path()
        agent = LAIAgent(settings=Settings(project_root=Path(temp_dir), monitor_port=0))
        agent.run_cycle()
        snapshot = agent.snapshot()
        creative_zone = snapshot["creative_zone"]
        self.assertIn("creative_energy", creative_zone)
        self.assertGreaterEqual(creative_zone["creative_energy"], 0.0)
        self.assertIn("modes", creative_zone)
        self.assertIn("3d", creative_zone["modes"])
        self.assertIn("2d", creative_zone["modes"])
        self.assertIn("sheet", creative_zone["modes"])
        self.assertIn("self", creative_zone["modes"])
        self.assertTrue(creative_zone["tool_access"]["problem_visualization"])


if __name__ == "__main__":
    unittest.main()
