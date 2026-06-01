"""Environment and lifecycle tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.embodiment.body_model import BodyModel
from LAI.environment.game_bridge import GameBridge
from LAI.perception.environment_reader import EnvironmentReader
from LAI.tests import workspace_temp_path


class AgentEnvironmentTests(unittest.TestCase):
    def test_agent_cycle_produces_snapshot(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), monitor_port=8877)
        agent = LAIAgent(settings=settings)
        result = agent.run_cycle()
        self.assertIn("action", result)
        self.assertGreaterEqual(agent.snapshot()["memory_counts"]["short_term"], 1)
        self.assertIn("vision", result["state"])
        self.assertEqual(result["state"]["perception_source"], "generic")
        self.assertIn("dominant_state", result["emotions"])
        self.assertIn("appraisal", result)
        self.assertIn("body_state", result)
        self.assertIn("theory_of_mind", result)
        self.assertIn("life_narrative", result)
        snapshot = agent.snapshot()
        self.assertIn("perceived_environment", snapshot)
        self.assertIn("live_feed", snapshot)
        self.assertIsInstance(snapshot["live_feed"], list)

    def test_generic_environment_reader_returns_normalized_state(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        reader = EnvironmentReader(settings=settings)
        state = reader.read()
        self.assertEqual(state["environment"], "generic")
        self.assertIn("frame", state)
        self.assertIn("vision", state)
        self.assertIsInstance(state["inventory"], dict)
        self.assertGreaterEqual(len(state["people"]), 1)
        self.assertGreaterEqual(len(state["locations"]), 1)
        self.assertIn("weather", state)
        self.assertIn("daily_needs", state)
        self.assertIn("body_signals", state)
        self.assertIn("social_norms", state)
        self.assertIn("law_system", state)
        self.assertIn("citizens", state)
        self.assertIn("properties", state)
        self.assertIn("transport_options", state)
        self.assertEqual(state["world_model"]["year"], 2010)
        self.assertIn("city", state)
        self.assertGreaterEqual(len(state["districts"]), 8)
        self.assertGreaterEqual(len(state["buildings"]), 12)
        self.assertGreaterEqual(len(state["citizens"]), 8)
        self.assertIn("face_pose_summary", state)
        self.assertIn("social_signal_summary", state["vision"])
        self.assertGreaterEqual(len(state["people"]), 1)
        self.assertIn("face_expression", state["people"][0])
        self.assertIn("posture", state["people"][0])
        self.assertIn("social_readability", state["people"][0])
        self.assertIn("comfort_signal", state["people"][0])

    def test_body_model_responds_to_face_pose_signals(self) -> None:
        model = BodyModel()
        state = {
            "daily_needs": {"hunger": 0.3, "thirst": 0.2, "comfort": 0.5, "social": 0.6},
            "threat_level": 0.1,
            "face_pose_summary": {
                "average_comfort_signal": 0.2,
                "average_social_readability": 0.1,
                "dominant_expression": "tense",
                "dominant_posture": "guarded",
                "body_language_tension": 0.8,
            },
            "status": "walking",
        }
        updated = model.update_from_state(state)
        self.assertLess(updated["comfort"], 0.5)
        self.assertGreater(updated["social_need"], 0.6)
        self.assertGreater(updated["strain"], 0.2)

    def test_minecraft_environment_reader_surfaces_entities_and_blocks(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="minecraft")
        reader = EnvironmentReader(settings=settings)
        state = reader.read()
        self.assertEqual(state["environment"], "minecraft")
        self.assertGreaterEqual(len(state["entities"]), 1)
        self.assertGreaterEqual(len(state["blocks"]), 1)
        self.assertEqual(state["vision"]["source"], "minecraft")
        self.assertGreaterEqual(len(state["people"]), 1)

    def test_game_bridge_returns_commands_and_world_state(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        bridge = GameBridge(settings=settings)
        result = bridge.execute({"type": "explore", "mission": "explore_area"})
        self.assertIn("commands", result)
        self.assertGreaterEqual(len(result["commands"]), 1)
        self.assertIn("world_state", result)
        self.assertEqual(result["world_state"]["status"], "exploring")

    def test_minecraft_bridge_collect_resource_updates_inventory(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="minecraft")
        bridge = GameBridge(settings=settings)
        before = bridge.minecraft_adapter.read_state()["inventory"]["wood"]
        result = bridge.execute({"type": "collect_resource", "mission": "collect_resources"})
        after = result["world_state"]["inventory"]["wood"]
        self.assertGreater(after, before)

    def test_social_world_action_can_help_person(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        bridge = GameBridge(settings=settings)
        result = bridge.execute({"type": "help_person", "mission": "build_community"})
        self.assertEqual(result["world_state"]["status"], "helping")
        self.assertGreaterEqual(len(result["commands"]), 1)

    def test_real_life_actions_update_daily_state(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        bridge = GameBridge(settings=settings)
        result = bridge.execute({"type": "eat", "mission": "self_care"})
        self.assertEqual(result["world_state"]["status"], "eating")
        self.assertIn("daily_needs", result["world_state"])

    def test_civic_actions_update_legal_and_reputation_state(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        bridge = GameBridge(settings=settings)
        result = bridge.execute({"type": "comply_with_law", "mission": "civic_life"})
        self.assertEqual(result["world_state"]["status"], "complying")
        self.assertIn("legal_status", result["world_state"])
        self.assertIn("reputation_field", result["world_state"])

    def test_money_actions_change_city_economy_state(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), environment_mode="generic")
        bridge = GameBridge(settings=settings)
        before = bridge.generic_adapter.read_state()["inventory"]["credits"]
        result = bridge.execute({"type": "work", "mission": "daily_life"})
        after = result["world_state"]["inventory"]["credits"]
        self.assertGreater(after, before)
        self.assertGreater(result.get("money_delta", 0), 0)
        self.assertIn("workplaces", result["world_state"])


if __name__ == "__main__":
    unittest.main()
