"""Phase 16 UI automation tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.ui_automation import UIAutomationSession


class Phase16UIAutomationTests(unittest.TestCase):
    def test_ui_automation_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "ui_automation_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 16)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_ui_session_builds_actions_and_screenshot_artifact(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        session = UIAutomationSession(workspace_root)
        actions = [
            session.focus_window("Google Chrome"),
            session.wait_for_window("Google Chrome", timeout_seconds=10),
            session.click(120, 240),
            session.type_text("lai automation", submit=True),
            session.wait(1.5),
        ]
        workflow = session.build_sequence(actions)
        capture = session.capture_screenshot("browser_loaded")
        self.assertEqual(workflow["workflow_type"], "ui_automation")
        self.assertEqual(workflow["step_count"], 5)
        self.assertTrue(Path(capture["path"]).exists())
        self.assertIn("frame", capture)


if __name__ == "__main__":
    unittest.main()
