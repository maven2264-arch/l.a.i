"""Phase 24 integrated runtime tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.integrated_runtime import IntegratedPersonalAgentRuntime


class Phase24IntegratedRuntimeTests(unittest.TestCase):
    def test_integrated_runtime_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "integrated_runtime_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 24)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_run_goal_pipeline_returns_integrated_outputs(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        runtime = IntegratedPersonalAgentRuntime(workspace_root)
        result = runtime.run_goal_pipeline(
            goal="create project shell and report completion",
            preferred_apps=["vscode", "chrome"],
            ingest_urls=[],
            max_cycles=8,
        )
        self.assertEqual(result["goal"], "create project shell and report completion")
        self.assertIn("queue_state", result)
        self.assertIn("latest_report", result)
        self.assertIn("improvement_report", result)
        self.assertIn("optimization_report", result)
        self.assertTrue((workspace_root / "tasks" / "runtime_state.json").exists())


if __name__ == "__main__":
    unittest.main()
