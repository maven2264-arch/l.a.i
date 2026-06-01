"""Phase 9 recovery and fallback tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.task_recovery import TaskRecoveryEngine


class Phase9RecoveryTests(unittest.TestCase):
    def test_recovery_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "recovery_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 9)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_verified_outcome_is_accepted(self) -> None:
        engine = TaskRecoveryEngine(max_retries=2)
        task = {
            "task_id": "task-1-1",
            "title": "Prepare browser automation flow",
            "verification_target": "browser automation steps are ready for execution",
        }
        evaluation = engine.evaluate(
            task,
            {"status": "success", "message": "Browser automation steps are ready for execution"},
        )
        decision = engine.next_action(task, evaluation, attempts=0)
        self.assertTrue(evaluation["verified"])
        self.assertEqual(decision["decision"], "accept")

    def test_unverified_outcome_retries_then_falls_back(self) -> None:
        engine = TaskRecoveryEngine(max_retries=1)
        task = {
            "task_id": "task-2-1",
            "category": "script",
            "title": "Generate executable scripts",
            "verification_target": "script generation requirements are captured",
        }
        evaluation = engine.evaluate(task, {"status": "failed", "message": "No script was produced"})
        retry = engine.next_action(task, evaluation, attempts=0)
        fallback = engine.next_action(task, evaluation, attempts=1)
        self.assertFalse(evaluation["verified"])
        self.assertEqual(retry["decision"], "retry")
        self.assertEqual(fallback["decision"], "fallback")
        self.assertTrue(fallback["fallback"]["task_id"].endswith("-fallback"))


if __name__ == "__main__":
    unittest.main()
