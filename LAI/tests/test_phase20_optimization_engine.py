"""Phase 20 optimization engine tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.optimization_engine import OptimizationEngine


class Phase20OptimizationEngineTests(unittest.TestCase):
    def test_optimization_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "optimization_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 20)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_build_plan_returns_ranked_proposals_and_refactor_targets(self) -> None:
        engine = OptimizationEngine()
        improvement_report = {
            "recommendations": [
                "Create a stronger fallback path for step: open browser",
                "Promote stable successful steps into reusable helpers.",
                "Reuse learned behaviors before generating new execution paths.",
            ],
            "repeated_steps": ["open browser", "write script"],
        }
        memory_snapshot = {
            "long_term": {
                "reusable_snippets": [
                    {"name": "write_json"},
                    {"name": "safe_name"},
                ]
            }
        }
        plan = engine.build_plan(improvement_report, memory_snapshot)
        self.assertGreaterEqual(plan["proposal_count"], 3)
        self.assertTrue(plan["proposals"])
        self.assertTrue(plan["refactor_targets"])
        self.assertEqual(plan["proposals"][0]["priority"], "high")


if __name__ == "__main__":
    unittest.main()
