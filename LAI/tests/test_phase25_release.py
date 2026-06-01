"""Phase 25 final release tests."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from LAI.tests import workspace_temp_path
from LAI_PERSONAL_AGENT.phase25_release import Phase25ReleaseValidator


class Phase25ReleaseTests(unittest.TestCase):
    def test_phase25_manifest_exists(self) -> None:
        root = Path(__file__).resolve().parents[2]
        manifest_path = root / "LAI_PERSONAL_AGENT" / "docs" / "phase25_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["phase"], 25)
        self.assertEqual(manifest["agent_name"], "LAI")

    def test_phase25_validator_writes_report(self) -> None:
        source_root = Path(__file__).resolve().parents[2]
        source_docs = source_root / "LAI_PERSONAL_AGENT" / "docs"
        workspace_root = workspace_temp_path() / "LAI_PERSONAL_AGENT"
        docs_root = workspace_root / "docs"
        memory_root = workspace_root / "memory"
        docs_root.mkdir(parents=True, exist_ok=True)
        memory_root.mkdir(parents=True, exist_ok=True)

        for manifest in Phase25ReleaseValidator.REQUIRED_MANIFESTS:
            (docs_root / manifest).write_text("{}", encoding="utf-8")
        for file_name in ("memory_short.json", "memory_long.json", "memory_forever.json"):
            (memory_root / file_name).write_text("{}", encoding="utf-8")
        (docs_root / "phase25_manifest.json").write_text(
            (source_docs / "phase25_manifest.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

        validator = Phase25ReleaseValidator(workspace_root)
        report = validator.validate()

        self.assertEqual(report["phase"], 25)
        self.assertTrue(report["all_phases_completed"])
        self.assertEqual(report["status"], "passed")
        self.assertTrue((docs_root / "phase25_completion_report.json").exists())


if __name__ == "__main__":
    unittest.main()
