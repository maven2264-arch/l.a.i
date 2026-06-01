"""Lifecycle behavior tests including always-on execution."""

from __future__ import annotations

import unittest
from pathlib import Path

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.core.lifecycle import AgentLifecycle
from LAI.tests import workspace_temp_path


class LifecycleTests(unittest.TestCase):
    def test_run_forever_obeys_max_cycles(self) -> None:
        temp_dir = workspace_temp_path()
        settings = Settings(project_root=Path(temp_dir), monitor_port=0, cycle_interval_sec=0.0)
        agent = LAIAgent(settings=settings)
        lifecycle = AgentLifecycle(agent=agent, settings=settings)
        lifecycle.start()
        lifecycle.run_forever(max_cycles=2)
        self.assertGreaterEqual(agent.cycle_count, 2)


if __name__ == "__main__":
    unittest.main()
