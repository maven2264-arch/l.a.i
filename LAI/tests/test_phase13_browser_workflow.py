"""Phase 13 browser workflow tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.app_registry import AppAvailabilityRegistry
from LAI_PERSONAL_AGENT.browser_workflow import BrowserWorkflowPlanner


class Phase13BrowserWorkflowTests(unittest.TestCase):
    def test_browser_workflow_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "browser_workflow_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 13)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_search_flow_uses_available_preferred_browser(self) -> None:
        workspace_root = workspace_temp_path()
        fake_chrome = workspace_root / "chrome.exe"
        fake_chrome.write_text("", encoding="utf-8")
        registry = AppAvailabilityRegistry(custom_paths={"chrome": [fake_chrome]})
        planner = BrowserWorkflowPlanner(registry=registry)
        flow = planner.build_search_flow("python vscode project libs", preferred_browser="chrome")
        self.assertEqual(flow["browser"], "chrome")
        self.assertTrue(flow["browser_available"])
        self.assertIn("google.com/search", flow["target_url"])
        self.assertIn("python", flow["normalized_query"])

    def test_navigation_flow_normalizes_plain_domain(self) -> None:
        planner = BrowserWorkflowPlanner()
        flow = planner.build_navigation_flow("example.com/docs", preferred_browser="edge")
        self.assertEqual(flow["flow_type"], "navigate")
        self.assertTrue(flow["target_url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()
