"""Phase 6 semantic intent tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.semantic_intelligence import SemanticIntentEngine


class Phase6SemanticIntelligenceTests(unittest.TestCase):
    def test_semantic_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "semantic_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 6)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_goal_profile_builds_embedding_and_keywords(self) -> None:
        engine = SemanticIntentEngine()
        profile = engine.build_goal_profile(
            "build py proj in vscode and search chrome for libs",
            steps=["open vscode", "search browser for python libs"],
        )
        self.assertEqual(profile["normalized_goal"], "build python project in vs code and search chrome for libs")
        self.assertTrue(profile["embedding"])
        self.assertIn("python", profile["keywords"])
        self.assertGreater(profile["robustness_score"], 0.5)

    def test_similarity_and_best_match_handle_fuzzy_terms(self) -> None:
        engine = SemanticIntentEngine()
        score = engine.similarity("open vscode project", "open vs code proj")
        match = engine.match_best("chrme srch python libs", ["open chrome search python libraries", "write excel report"])
        self.assertGreater(score, 0.3)
        self.assertEqual(match["best_match"]["candidate"], "open chrome search python libraries")


if __name__ == "__main__":
    unittest.main()
