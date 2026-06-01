"""Phase 10 script factory tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.script_factory import ScriptFactory


class Phase10ScriptFactoryTests(unittest.TestCase):
    def test_script_factory_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "script_factory_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 10)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_python_script_generation_and_write(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        factory = ScriptFactory(workspace_root)
        script = factory.build_python_script(
            function_name="Build Planner",
            goal="Build a planner module",
            steps=["create config", "write module", "print result"],
        )
        target = factory.write_script(script)
        content = target.read_text(encoding="utf-8")
        self.assertEqual(script["language"], "python")
        self.assertIn("def build_planner()", content)
        self.assertIn("results.append", content)
        self.assertTrue(target.exists())

    def test_powershell_script_generation(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        factory = ScriptFactory(workspace_root)
        script = factory.build_powershell_script(
            function_name="Browser Search",
            goal="Open browser research flow",
            steps=["open browser", "search query", "collect results"],
        )
        self.assertEqual(script["language"], "powershell")
        self.assertIn("function browser_search", script["content"].lower())
        self.assertIn("$results", script["content"])


if __name__ == "__main__":
    unittest.main()
