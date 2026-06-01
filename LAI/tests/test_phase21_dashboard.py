"""Phase 21 dashboard tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


class Phase21DashboardTests(unittest.TestCase):
    def test_dashboard_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "dashboard_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 21)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_index_contains_operations_board_and_embedded_dashboard(self) -> None:
        root = Path(__file__).resolve().parents[2]
        index_path = root / "index.html"
        content = index_path.read_text(encoding="utf-8")
        self.assertIn("LAI Operations Board", content)
        self.assertIn('id="lai-live-dashboard"', content)
        self.assertIn("http://127.0.0.1:8765/dashboard", content)
        self.assertIn("Completed 20 / 25", content)


if __name__ == "__main__":
    unittest.main()
