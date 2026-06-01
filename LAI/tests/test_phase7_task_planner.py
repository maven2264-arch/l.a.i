"""Phase 7 task planner tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.task_planner import JsonTaskPlanner


class Phase7TaskPlannerTests(unittest.TestCase):
    def test_task_plan_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "task_plan_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 7)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_build_plan_returns_machine_readable_steps(self) -> None:
        planner = JsonTaskPlanner()
        plan = planner.build_plan(
            "build python project in vscode and search chrome for needed libraries",
            phase=7,
            preferred_apps=["chrome", "vscode"],
        )
        self.assertEqual(plan["agent_name"], "LAI")
        self.assertEqual(plan["phase"], 7)
        self.assertTrue(plan["steps"])
        self.assertEqual(plan["steps"][0]["step_number"], 1)
        self.assertIn("semantic_profile", plan)
        self.assertIn("keywords", plan["semantic_profile"])
        self.assertIn("chrome", plan["preferred_apps"])

    def test_goal_without_browser_terms_still_gets_core_steps(self) -> None:
        planner = JsonTaskPlanner()
        plan = planner.build_plan("create helper module for task memory", phase=7)
        categories = [step["category"] for step in plan["steps"]]
        self.assertIn("project", categories)
        self.assertIn("script", categories)
        self.assertIn("report", categories)


if __name__ == "__main__":
    unittest.main()
