"""Phase 4 personal memory tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.memory_tools import PersonalMemoryManager


class Phase4MemoryTests(unittest.TestCase):
    def test_memory_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "memory_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 4)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_memory_manager_creates_and_updates_all_tiers(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        manager = PersonalMemoryManager(workspace_root)

        short_payload = manager.update_short_term(
            session_goal="build task planner",
            active_step="create memory manager",
            event={"kind": "phase", "status": "running"},
        )
        long_payload = manager.update_long_term(
            knowledge="Task plans should remain machine-readable.",
            snippet={"name": "write_json", "language": "python"},
            behavior="Prefer stable JSON schemas for persisted state.",
        )
        forever_payload = manager.update_forever(
            task_result={"goal": "build task planner", "status": "completed"},
            decision={"choice": "use json files first", "reason": "phase 4 shell"},
            improvement="Add memory update hooks after every step in later phases.",
        )

        self.assertEqual(short_payload["session_goal"], "build task planner")
        self.assertTrue(long_payload["project_knowledge"])
        self.assertTrue(forever_payload["task_history"])
        snapshot = manager.snapshot()
        self.assertIn("short_term", snapshot)
        self.assertIn("long_term", snapshot)
        self.assertIn("forever", snapshot)
        self.assertTrue((workspace_root / "memory" / "memory_short.json").exists())
        self.assertTrue((workspace_root / "memory" / "memory_long.json").exists())
        self.assertTrue((workspace_root / "memory" / "memory_forever.json").exists())


if __name__ == "__main__":
    unittest.main()
