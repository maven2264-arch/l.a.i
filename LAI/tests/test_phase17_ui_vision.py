"""Phase 17 UI vision tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.ui_automation import UIAutomationSession
from LAI_PERSONAL_AGENT.ui_vision import UIVisionPlanner


class Phase17UIVisionTests(unittest.TestCase):
    def test_ui_vision_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "ui_vision_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 17)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_analyze_target_returns_ranked_candidates(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        session = UIAutomationSession(workspace_root)
        screenshot = session.capture_screenshot("search_page")
        planner = UIVisionPlanner()
        analysis = planner.analyze_target(screenshot, "search bar")
        self.assertTrue(analysis["frame_available"])
        self.assertTrue(analysis["candidates"])
        self.assertEqual(analysis["best_candidate"]["label"], "search bar")

    def test_analysis_can_be_saved(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        planner = UIVisionPlanner()
        analysis = {
            "target_description": "address bar",
            "best_candidate": {"label": "address bar", "x": 620, "y": 52},
        }
        target = planner.save_analysis(workspace_root, analysis, label="address_bar")
        self.assertTrue(target.exists())


if __name__ == "__main__":
    unittest.main()
