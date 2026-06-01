"""Phase 11 shell runner tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.script_factory import ScriptFactory
from LAI_PERSONAL_AGENT.shell_runner import SafeShellRunner


class Phase11ShellRunnerTests(unittest.TestCase):
    def test_shell_runner_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "shell_runner_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 11)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_python_script_executes_and_captures_output(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        factory = ScriptFactory(workspace_root)
        runner = SafeShellRunner(workspace_root)
        script = factory.build_python_script(
            function_name="Echo Planner",
            goal="echo planning markers",
            steps=["alpha", "beta"],
        )
        target = factory.write_script(script)
        result = runner.run_python_script(target)
        self.assertTrue(result["success"])
        self.assertIn("alpha", result["stdout"])

    def test_powershell_inline_command_executes(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        runner = SafeShellRunner(workspace_root)
        result = runner.run_powershell_inline('Write-Output "lai-shell-ok"')
        self.assertTrue(result["success"])
        self.assertIn("lai-shell-ok", result["stdout"].lower())

    def test_dangerous_inline_command_is_blocked(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        runner = SafeShellRunner(workspace_root)
        with self.assertRaises(ValueError):
            runner.run_powershell_inline("Remove-Item -Recurse C:\\temp")


if __name__ == "__main__":
    unittest.main()
