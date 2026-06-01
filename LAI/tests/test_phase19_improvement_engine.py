"""Phase 19 improvement engine tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.improvement_engine import PersonalImprovementEngine


class Phase19ImprovementEngineTests(unittest.TestCase):
    def test_improvement_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "improvement_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 19)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_analyze_returns_recommendations_for_repeated_patterns(self) -> None:
        engine = PersonalImprovementEngine()
        latest_report = {
            "status": "completed",
            "events": [
                {"step": "open browser", "status": "ok"},
                {"step": "open browser", "status": "ok"},
                {"step": "write script", "status": "success"},
            ],
        }
        memory_snapshot = {
            "long_term": {
                "learned_behaviors": [{"value": "Use stable schemas first."}],
            },
            "forever": {
                "task_history": [
                    {"step": "open browser", "status": "ok"},
                    {"step": "open browser", "status": "failed"},
                    {"step": "write script", "status": "completed"},
                ]
            },
        }
        result = engine.analyze(latest_report, memory_snapshot)
        self.assertEqual(result["report_status"], "completed")
        self.assertGreaterEqual(len(result["recommendations"]), 2)
        self.assertIn("open browser", result["repeated_steps"])


if __name__ == "__main__":
    unittest.main()
