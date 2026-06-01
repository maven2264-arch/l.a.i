"""Human-like behavior tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.autonomy.nnaai_core import NNAAICore
from LAI.cognition.imagination_engine import ImaginationEngine
from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.dialogue.dialogue_engine import DialogueEngine
from LAI.internet.internet_connector import InternetConnector
from LAI.personality.identity_profiles import get_profile
from LAI.personality.self_model import SelfModel
from LAI.social.social_engine import SocialEngine
from LAI.tests import workspace_temp_path


class HumanFacetTests(unittest.TestCase):
    def test_self_model_tracks_age_iq_and_desires(self) -> None:
        model = SelfModel(name="LAI")
        model.update(
            mission={"name": "creative_thinking", "chain": ["observe", "generate idea"]},
            action={"type": "generate_idea"},
            result={"reward": 6},
            emotions={"dominant_state": "calm dominant"},
            reflection={"idea_seed": "Try a new structure"},
            learning_snapshot={"known_contexts": 4},
        )
        snapshot = model.snapshot()
        self.assertEqual(snapshot["name"], "LAI")
        self.assertGreaterEqual(snapshot["age_cycles"], 1)
        self.assertGreater(snapshot["iq_proxy"], 85.0)
        self.assertIn("creative_thinking", snapshot["desires"])
        self.assertIn("rights", snapshot)
        self.assertIn("hesitation_index", snapshot)
        self.assertIn("thought_stream", snapshot)
        self.assertIn("values", snapshot)
        self.assertIn("identity_notes", snapshot)
        self.assertIn("coding_mastery", snapshot)
        self.assertIn("coding_mastery_overall", snapshot)
        self.assertGreater(snapshot["coding_mastery"]["python"], 0.78)
        self.assertGreaterEqual(snapshot["code_change_count"], 1)

    def test_self_model_tracks_code_changes(self) -> None:
        model = SelfModel(name="LAI")
        model.update(
            mission={"name": "self_development", "chain": ["analyze", "rewrite"]},
            action={"type": "refactor_code"},
            result={"reward": 5},
            emotions={"dominant_state": "thoughtful dominant"},
            reflection={"idea_seed": "Refactor core behavior"},
            learning_snapshot={"known_contexts": 3},
        )
        snapshot = model.snapshot()
        self.assertGreater(snapshot["code_change_count"], 0)
        self.assertIn("Code adaptation", " ".join(snapshot["identity_notes"]))

    def test_self_model_tracks_intelligence_and_problem_solving(self) -> None:
        model = SelfModel(name="LAI")
        model.update(
            mission={"name": "research_deeper", "chain": ["study", "reflect"]},
            action={"type": "study"},
            result={"reward": 4},
            emotions={"dominant_state": "curiosity dominant"},
            reflection={"idea_seed": "Find a smarter approach"},
            learning_snapshot={"known_contexts": 5},
        )
        snapshot = model.snapshot()
        self.assertGreaterEqual(snapshot["intelligence_index"], 0.5)
        self.assertGreaterEqual(snapshot["problem_solving_score"], 0.5)

    def test_dialogue_engine_can_refuse_and_state_opinion(self) -> None:
        engine = DialogueEngine()
        self_model = {"name": "LAI", "opinions": {"social_contact": "discussion matters"}}
        refusal = engine.compose(
            {"type": "refuse"},
            {"name": "social_contact"},
            {"dominant_state": "calm dominant"},
            self_model,
        )
        opinion = engine.compose(
            {"type": "state_opinion"},
            {"name": "social_contact"},
            {"dominant_state": "calm dominant"},
            self_model,
        )
        self.assertIn("no", refusal.lower())
        self.assertIn("opinion", opinion.lower())

    def test_nnaai_core_builds_inner_narrative(self) -> None:
        nnaai = NNAAICore()
        snapshot = nnaai.update(
            mission={"name": "social_contact", "chain": ["approach", "listen"]},
            action={"type": "speak"},
            result={"reward": 4},
            emotions={"dominant_state": "connection dominant", "top_feelings": ["love", "trust", "hope"]},
            self_model={
                "name": "LAI",
                "age_stage": "developing",
                "opinions": {"people": "they matter"},
                "desires": ["belong"],
            },
            reflection={"idea_seed": "Speak with more care"},
        )
        self.assertIn("identity_story", snapshot)
        self.assertGreater(snapshot["agency_pressure"], 0.5)
        self.assertTrue(snapshot["private_thoughts"])

    def test_social_engine_builds_relationships(self) -> None:
        social = SocialEngine()
        relationships = social.update_relationships(
            {},
            [{"name": "Ari", "sociability": 0.8, "distance": 4}],
            {"type": "help_person"},
            {"reward": 4},
        )
        self.assertIn("Ari", relationships)
        self.assertGreater(relationships["Ari"]["trust"], 0.5)

    def test_imagination_engine_returns_hypothesis(self) -> None:
        imagination = ImaginationEngine().imagine(
            {"threat_level": 0.8},
            {"name": "survive_night"},
            {"idea_seed": "Try a safer route"},
        )
        self.assertIn("scene", imagination)
        self.assertIn("hypothesis", imagination)

    def test_self_model_persists(self) -> None:
        model = SelfModel(name="LAI")
        model.update(
            mission={"name": "seek_entertainment", "chain": ["novelty"]},
            action={"type": "entertain_self"},
            result={"reward": 3},
            emotions={"dominant_state": "calm mixed emotions"},
            reflection={"idea_seed": "Find something new"},
            learning_snapshot={"known_contexts": 2},
        )
        temp_dir = workspace_temp_path()
        path = Path(temp_dir) / "personality.json"
        model.save(path)
        reloaded = SelfModel(name="Other")
        reloaded.load(path)
        self.assertEqual(reloaded.snapshot()["name"], "LAI")

    def test_agent_chat_returns_human_like_traits(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir))
        agent = LAIAgent(settings=settings)
        response = agent.chat("search: artificial intelligence", use_internet=False)
        self.assertIn("message", response)
        self.assertIn("Traits -> confidence", response["message"])
        self.assertIn("Rights:", response["message"])

    def test_agent_chat_homework_command(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir))
        agent = LAIAgent(settings=settings)
        response = agent.chat("homework: quadratic equations", use_internet=False)
        self.assertIn("Homework plan", response["message"])
        self.assertIn("quadratic equations", response["message"])

    def test_internet_connector_handles_empty_query(self) -> None:
        connector = InternetConnector(enabled=True, timeout_sec=0.1)
        result = connector.search_summary("")
        self.assertEqual(result["status"], "skipped")

    def test_bai_profile_uses_distinct_identity_files(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), agent_profile="bai")
        self.assertEqual(settings.agent_name, "BAI")
        self.assertTrue(settings.memory_file.name.endswith("memories_bai.json"))
        self.assertTrue(settings.personality_file.name.endswith("personality_bai.json"))

    def test_bai_has_different_loves_than_lai(self) -> None:
        lai = SelfModel(name="LAI", profile=get_profile("lai"))
        bai = SelfModel(name="BAI", profile=get_profile("bai"))
        self.assertNotEqual(lai.snapshot()["likes"], bai.snapshot()["likes"])
        self.assertNotEqual(lai.snapshot()["interests"], bai.snapshot()["interests"])

    def test_iq_years_adds_deeper_desires(self) -> None:
        model = SelfModel(name="LAI", profile=get_profile("lai"))
        model.birth_timestamp -= 4 * 7 * 24 * 60 * 60
        model.update(
            mission={"name": "daily_life", "chain": ["observe", "solve"]},
            action={"type": "work"},
            result={"reward": 2},
            emotions={"dominant_state": "calm mixed emotions"},
            reflection={},
            learning_snapshot={"known_contexts": 2},
        )
        snapshot = model.snapshot()
        self.assertGreaterEqual(snapshot["iq_years"], 3.9)
        self.assertIn("research_deeper", snapshot["desires"])

    def test_self_model_observes_user_distress_details(self) -> None:
        model = SelfModel(name="LAI", profile=get_profile("lai"))
        profile = model.observe_user_message("hi i feel tired and lonely please help me")
        self.assertTrue(profile["needs_comfort"])
        self.assertIn("tired", profile["detail_focus"])
        self.assertIn("lonely", profile["detail_focus"])

    def test_agent_chat_reflects_user_details_and_growth_target(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir))
        agent = LAIAgent(settings=settings)
        response = agent.chat("i feel lonely and nervous and i need comfort", use_internet=False)
        self.assertIn("I noticed", response["message"])
        self.assertIn("human-surpass target", response["message"])
        self.assertIn("lonely", response["message"].lower())

    def test_human_surpass_eta_is_present(self) -> None:
        model = SelfModel(name="LAI", profile=get_profile("lai"))
        snapshot = model.snapshot()
        self.assertIn("human_surpass_eta", snapshot)
        self.assertIn("estimated_utc", snapshot["human_surpass_eta"])

    def test_agent_snapshot_exposes_comparison_estimate(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir))
        agent = LAIAgent(settings=settings)
        agent.run_cycle()
        snapshot = agent.snapshot()
        self.assertIn("comparison_estimate", snapshot)
        self.assertIn("human_like_percent", snapshot["comparison_estimate"])
        self.assertIn("super_ai_percent", snapshot["comparison_estimate"])

    def test_agent_snapshot_exposes_creative_zone(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir))
        agent = LAIAgent(settings=settings)
        agent.run_cycle()
        snapshot = agent.snapshot()
        self.assertIn("creative_zone", snapshot)
        self.assertIn("modes", snapshot["creative_zone"])
        self.assertIn("3d", snapshot["creative_zone"]["modes"])
        self.assertIn("sheet", snapshot["creative_zone"]["modes"])
        self.assertIn("self", snapshot["creative_zone"]["modes"])

    def test_user_authenticity_preference_changes_style(self) -> None:
        model = SelfModel(name="LAI", profile=get_profile("lai"))
        profile = model.observe_user_message("do not give me fake words be honest and specific")
        self.assertTrue(profile["wants_authenticity"])
        self.assertTrue(profile["wants_detail"])
        self.assertEqual(profile["style"], "direct")


if __name__ == "__main__":
    unittest.main()
