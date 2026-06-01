"""Phase 22 queue runtime tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.goal_sharding import GoalSharder
from LAI_PERSONAL_AGENT.task_queue_runtime import TaskQueueRuntime


class Phase22QueueRuntimeTests(unittest.TestCase):
    def test_queue_runtime_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "queue_runtime_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 22)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_enqueue_and_run_cycle_updates_state(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        sharder = GoalSharder()
        shard_plan = sharder.shard_goal("create helper module and report status", phase=22)
        runtime = TaskQueueRuntime(workspace_root)
        state_after_enqueue = runtime.enqueue_goal(shard_plan)
        self.assertEqual(len(state_after_enqueue["queued_goals"]), 1)

        state_after_cycle = runtime.run_background_cycle(max_tasks=10)
        self.assertGreaterEqual(state_after_cycle["last_cycle"]["processed_tasks"], 1)
        goal_state = state_after_cycle["queued_goals"][0]
        self.assertIn(goal_state["status"], {"running", "completed", "failed"})
        self.assertTrue((workspace_root / "tasks" / "runtime_state.json").exists())


if __name__ == "__main__":
    unittest.main()
