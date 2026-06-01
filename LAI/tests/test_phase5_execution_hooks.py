"""Phase 5 execution hook tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.execution_state import ExecutionStateRecorder


class Phase5ExecutionHookTests(unittest.TestCase):
    def test_execution_hooks_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "execution_hooks_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 5)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_record_step_updates_reporting_and_memory(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        recorder = ExecutionStateRecorder(workspace_root)
        run = recorder.start_goal(goal="build planner shell", phase=5)
        recorder.record_step(
            run,
            step="define schema",
            status="ok",
            message="Schema created",
            details={"kind": "json"},
            knowledge="Schemas should be versionable.",
            snippet={"name": "schema_writer", "language": "python"},
            behavior="Record every step immediately after it succeeds.",
            improvement="Add retries around future filesystem steps.",
        )
        report = recorder.finalize_goal(run, status="completed", improvements=["Keep hooks lightweight."])

        snapshot = recorder.memory.snapshot()
        latest_report = recorder.history.load_latest_report()
        self.assertEqual(report["status"], "completed")
        self.assertEqual(latest_report["run_id"], report["run_id"])
        self.assertTrue(snapshot["short_term"]["recent_events"])
        self.assertTrue(snapshot["long_term"]["project_knowledge"])
        self.assertTrue(snapshot["forever"]["task_history"])


if __name__ == "__main__":
    unittest.main()
