"""Phase 1 runtime contract tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


class Phase1ContractTests(unittest.TestCase):
    def test_runtime_contract_is_present_and_lai_named(self) -> None:
        root = Path(__file__).resolve().parents[2]
        contract_path = root / "LAI" / "docs" / "runtime_contract.json"
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
        self.assertEqual(contract["agent_name"], "LAI")
        self.assertEqual(contract["phase"], 1)
        self.assertTrue(contract["runtime_identity"]["not_chat_assistant"])
        self.assertTrue(contract["runtime_identity"]["not_game_ai"])

    def test_index_points_to_local_dashboard(self) -> None:
        root = Path(__file__).resolve().parents[2]
        index_path = root / "index.html"
        content = index_path.read_text(encoding="utf-8")
        self.assertIn("http://127.0.0.1:8765/dashboard", content)
        self.assertIn("LAI Runtime Entry", content)


if __name__ == "__main__":
    unittest.main()
