"""Phase 14 VS Code workspace tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.app_registry import AppAvailabilityRegistry
from LAI_PERSONAL_AGENT.vscode_workspace import VSCodeWorkspacePlanner


class Phase14VSCodeWorkspaceTests(unittest.TestCase):
    def test_vscode_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "vscode_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 14)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_workspace_artifacts_are_created(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        planner = VSCodeWorkspacePlanner(workspace_root)
        result = planner.create_workspace_artifacts("Productivity App")
        self.assertTrue(result["workspace_file"].exists())
        self.assertTrue(result["settings_file"].exists())
        self.assertTrue((result["project_root"] / "src").exists())
        self.assertTrue((result["project_root"] / "tests").exists())

    def test_launch_plan_uses_vscode_status(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        fake_code = workspace_root / "Code.exe"
        fake_code.write_text("", encoding="utf-8")
        registry = AppAvailabilityRegistry(custom_paths={"vscode": [fake_code]})
        planner = VSCodeWorkspacePlanner(workspace_root, registry=registry)
        artifacts = planner.create_workspace_artifacts("Planner")
        plan = planner.build_launch_plan(artifacts["workspace_file"])
        self.assertEqual(plan["application"], "vscode")
        self.assertTrue(plan["available"])
        self.assertEqual(Path(plan["detected_path"]), fake_code)


if __name__ == "__main__":
    unittest.main()
