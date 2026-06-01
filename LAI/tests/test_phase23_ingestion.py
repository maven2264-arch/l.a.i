"""Phase 23 trusted ingestion tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.trusted_ingestion import TrustedIngestionManager


class Phase23IngestionTests(unittest.TestCase):
    def test_ingestion_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "ingestion_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 23)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_trust_check_and_cache_content(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        manager = TrustedIngestionManager(workspace_root)
        self.assertTrue(manager.is_trusted_url("https://docs.python.org/3/library/json.html"))
        self.assertFalse(manager.is_trusted_url("https://untrusted.example.net/data"))

        entry = manager.cache_content(
            url="https://docs.python.org/3/library/json.html",
            content="json module documentation preview",
        )
        snapshot = manager.cache_snapshot()
        self.assertTrue(Path(entry["cached_path"]).exists())
        self.assertGreaterEqual(entry["content_length"], 10)
        self.assertTrue(snapshot["entries"])

    def test_untrusted_url_is_blocked(self) -> None:
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        workspace_root.mkdir(parents=True, exist_ok=True)
        manager = TrustedIngestionManager(workspace_root)
        with self.assertRaises(ValueError):
            manager.fetch_text("https://malicious.invalid/path")


if __name__ == "__main__":
    unittest.main()
