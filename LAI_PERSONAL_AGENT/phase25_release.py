"""Phase 25 release validator and completion reporter."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar


@dataclass(slots=True)
class Phase25ReleaseValidator:
    """Validates key build artifacts and emits a final completion report."""

    workspace_root: Path

    REQUIRED_MANIFESTS: ClassVar[tuple[str, ...]] = (
        "app_registry_manifest.json",
        "browser_workflow_manifest.json",
        "dashboard_manifest.json",
        "execution_hooks_manifest.json",
        "goal_sharding_manifest.json",
        "helper_library_manifest.json",
        "improvement_manifest.json",
        "ingestion_manifest.json",
        "integrated_runtime_manifest.json",
        "memory_manifest.json",
        "optimization_manifest.json",
        "project_scaffolder_manifest.json",
        "queue_runtime_manifest.json",
        "recovery_manifest.json",
        "reporting_manifest.json",
        "script_factory_manifest.json",
        "semantic_manifest.json",
        "shell_runner_manifest.json",
        "task_plan_manifest.json",
        "ui_automation_manifest.json",
        "ui_vision_manifest.json",
        "vscode_manifest.json",
        "workspace_manifest.json",
    )

    def _docs_root(self) -> Path:
        return self.workspace_root / "docs"

    def validate(self) -> dict[str, Any]:
        """Run final checks and write a completion report."""
        docs_root = self._docs_root()
        memory_root = self.workspace_root / "memory"
        missing_manifests = [
            name for name in self.REQUIRED_MANIFESTS if not (docs_root / name).exists()
        ]
        memory_files = {
            "memory_short.json": (memory_root / "memory_short.json").exists(),
            "memory_long.json": (memory_root / "memory_long.json").exists(),
            "memory_forever.json": (memory_root / "memory_forever.json").exists(),
        }

        passed = not missing_manifests and all(memory_files.values())
        report = {
            "phase": 25,
            "agent_name": "LAI",
            "status": "passed" if passed else "failed",
            "missing_manifests": missing_manifests,
            "memory_files": memory_files,
            "all_phases_completed": passed,
        }
        (docs_root / "phase25_completion_report.json").write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )
        return report
