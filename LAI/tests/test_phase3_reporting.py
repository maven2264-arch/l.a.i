"""Phase 3 structured logging and reporting tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.logging_tools import RunHistoryManager


class Phase3ReportingTests(unittest.TestCase):
    def test_reporting_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "reporting_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 3)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_run_history_manager_writes_history_and_report(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        manager = RunHistoryManager(workspace_root)
        run = manager.start_run(goal="verify reporting", phase=3)
        manager.append_event(run, step="prepare", status="ok", message="Workspace prepared")
        manager.append_event(run, step="report", status="ok", message="Report generated", details={"count": 1})
        report = manager.finalize_run(run, status="completed", improvements=["keep JSONL format stable"])

        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["event_count"], 2)
        self.assertTrue((workspace_root / "logs" / "run_history.jsonl").exists())
        self.assertTrue((workspace_root / "reports" / "latest_report.json").exists())
        self.assertEqual(manager.load_latest_report()["run_id"], report["run_id"])


if __name__ == "__main__":
    unittest.main()
