"""Phase 18 helper library tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.helper_library import HelperLibraryBuilder


class Phase18HelperLibraryTests(unittest.TestCase):
    def test_helper_library_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "helper_library_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 18)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_default_helper_library_is_generated(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        builder = HelperLibraryBuilder(workspace_root)
        result = builder.build_common_automation_helpers()
        self.assertEqual(result["module_name"], "automation_common")
        self.assertTrue(result["module_path"].exists())
        content = result["module_path"].read_text(encoding="utf-8")
        self.assertIn("def safe_name", content)
        self.assertIn("def ensure_directory", content)
        self.assertIn("def write_text_file", content)


if __name__ == "__main__":
    unittest.main()
