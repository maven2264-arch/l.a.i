"""VS Code workspace planning helpers for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from LAI_PERSONAL_AGENT.app_registry import AppAvailabilityRegistry


@dataclass(slots=True)
class VSCodeWorkspacePlanner:
    """Creates VS Code workspace artifacts and launch plans."""

    workspace_root: Path
    registry: AppAvailabilityRegistry = field(default_factory=AppAvailabilityRegistry)
    modules_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        self.modules_dir = self.workspace_root / "modules"
        self.modules_dir.mkdir(parents=True, exist_ok=True)

    def create_workspace_artifacts(
        self,
        project_name: str,
        folders: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a basic VS Code workspace file and editor settings."""
        folders = folders or ["src", "tests", "docs"]
        safe_project_name = _safe_name(project_name)
        project_root = self.modules_dir / safe_project_name
        project_root.mkdir(parents=True, exist_ok=True)
        for folder in folders:
            (project_root / folder).mkdir(parents=True, exist_ok=True)

        workspace_payload = {
            "folders": [{"path": str(project_root / folder)} for folder in folders],
            "settings": {
                "files.autoSave": "afterDelay",
                "python.defaultInterpreterPath": "python",
                "editor.formatOnSave": True,
            },
            "extensions": {
                "recommendations": [
                    "ms-python.python",
                    "ms-toolsai.jupyter",
                ]
            },
        }
        workspace_file = project_root / "{0}.code-workspace".format(safe_project_name)
        workspace_file.write_text(json.dumps(workspace_payload, indent=2), encoding="utf-8")

        settings_dir = project_root / ".vscode"
        settings_dir.mkdir(parents=True, exist_ok=True)
        settings_file = settings_dir / "settings.json"
        settings_file.write_text(json.dumps(workspace_payload["settings"], indent=2), encoding="utf-8")

        return {
            "project_name": project_name,
            "project_root": project_root,
            "workspace_file": workspace_file,
            "settings_file": settings_file,
            "folders": folders,
        }

    def build_launch_plan(self, workspace_file: Path) -> dict[str, Any]:
        """Return a structured VS Code launch workflow."""
        vscode_status = self.registry.check_app("vscode")
        return {
            "application": "vscode",
            "available": vscode_status["available"],
            "detected_path": vscode_status["detected_path"],
            "workspace_file": str(workspace_file),
            "launch_args": [str(workspace_file)],
            "steps": [
                "confirm VS Code availability",
                "launch VS Code with the workspace file",
                "wait for the editor window to load",
                "verify the workspace folders appear",
            ],
        }


def _safe_name(value: str) -> str:
    return "".join(character if character.isalnum() else "_" for character in value.lower()).strip("_") or "workspace"
