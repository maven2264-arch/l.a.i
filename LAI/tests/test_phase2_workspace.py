"""Phase 2 workspace shell tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI_PERSONAL_AGENT.configuration import PersonalAgentConfig


class Phase2WorkspaceTests(unittest.TestCase):
    def test_workspace_manifest_and_config_exist(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "workspace_manifest.json"
        config_path = root / "LAI_PERSONAL_AGENT" / "config" / "agent_config.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        config = json.loads(config_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["agent_name"], "LAI")
        self.assertEqual(manifest["phase"], 2)
        self.assertEqual(config["agent_name"], "LAI")
        self.assertIn("chrome", config["supported_apps"])

    def test_config_loader_reads_workspace_shell(self) -> None:
        root = Path(__file__).resolve().parents[2] / "LAI_PERSONAL_AGENT"
        config = PersonalAgentConfig.load(root)
        self.assertEqual(config.agent_name, "LAI")
        self.assertEqual(config.layout["memory"], "memory")
        self.assertTrue((root / config.layout["reports"]).exists())


if __name__ == "__main__":
    unittest.main()
