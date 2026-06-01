"""Phase 12 app availability tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.app_registry import AppAvailabilityRegistry


class Phase12AppRegistryTests(unittest.TestCase):
    def test_app_registry_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "app_registry_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 12)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_custom_path_can_mark_app_available(self) -> None:
        workspace_root = workspace_temp_path()
        fake_exe = workspace_root / "Code.exe"
        fake_exe.write_text("", encoding="utf-8")
        registry = AppAvailabilityRegistry(custom_paths={"vscode": [fake_exe]})
        result = registry.check_app("vscode")
        self.assertTrue(result["available"])
        self.assertEqual(Path(result["detected_path"]), fake_exe)

    def test_check_many_reports_available_and_missing(self) -> None:
        workspace_root = workspace_temp_path()
        fake_exe = workspace_root / "chrome.exe"
        fake_exe.write_text("", encoding="utf-8")
        registry = AppAvailabilityRegistry(custom_paths={"chrome": [fake_exe]})
        summary = registry.check_many(["chrome", "imaginary_app"])
        self.assertIn("chrome", summary["available_apps"])
        self.assertIn("imaginary_app", summary["missing_apps"])


if __name__ == "__main__":
    unittest.main()
