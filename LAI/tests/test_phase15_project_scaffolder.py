"""Phase 15 project scaffolder tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.project_scaffolder import ProjectScaffolder


class Phase15ProjectScaffolderTests(unittest.TestCase):
    def test_project_scaffolder_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "project_scaffolder_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 15)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_scaffold_python_project_creates_expected_files(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        scaffolder = ProjectScaffolder(workspace_root)
        result = scaffolder.scaffold_python_project("Productivity App")

        project_root = result["project_root"]
        self.assertTrue((project_root / "README.md").exists())
        self.assertTrue((project_root / "pyproject.toml").exists())
        self.assertTrue((project_root / "src" / "productivity_app" / "main.py").exists())
        self.assertTrue((project_root / "src" / "productivity_app" / "helpers.py").exists())
        self.assertTrue((project_root / "tests" / "test_smoke.py").exists())
        self.assertTrue((project_root / "scripts" / "run_project.ps1").exists())
        self.assertGreaterEqual(len(result["created_files"]), 6)


if __name__ == "__main__":
    unittest.main()
