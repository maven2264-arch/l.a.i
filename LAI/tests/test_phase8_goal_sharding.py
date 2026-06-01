"""Phase 8 goal sharding tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.goal_sharding import GoalSharder


class Phase8GoalShardingTests(unittest.TestCase):
    def test_goal_sharding_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "goal_sharding_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 8)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_shard_goal_creates_atomic_tasks_with_dependencies(self) -> None:
        sharder = GoalSharder()
        shard_plan = sharder.shard_goal(
            "build python project in vscode and search chrome for needed libraries",
            phase=8,
            preferred_apps=["chrome", "vscode"],
        )
        self.assertEqual(shard_plan["agent_name"], "LAI")
        self.assertTrue(shard_plan["atomic_tasks"])
        self.assertGreater(shard_plan["dependency_count"], 0)
        first_task = shard_plan["atomic_tasks"][0]
        self.assertIn("task_id", first_task)
        self.assertIn("verification_target", first_task)

    def test_execution_order_returns_atomic_task_ids(self) -> None:
        sharder = GoalSharder()
        shard_plan = sharder.shard_goal("create helper module for task memory", phase=8)
        order = sharder.execution_order(shard_plan)
        self.assertTrue(order)
        self.assertTrue(all(task_id.startswith("task-") for task_id in order))


if __name__ == "__main__":
    unittest.main()
