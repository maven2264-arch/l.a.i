"""Application availability checks for the LAI personal-agent shell."""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


KNOWN_EXECUTABLES: dict[str, list[str]] = {
    "chrome": ["chrome.exe"],
    "edge": ["msedge.exe"],
    "vscode": ["Code.exe"],
    "word": ["WINWORD.EXE"],
    "excel": ["EXCEL.EXE"],
    "powerpoint": ["POWERPNT.EXE"],
    "outlook": ["OUTLOOK.EXE"],
    "teams": ["ms-teams.exe", "Teams.exe"],
}


@dataclass(slots=True)
class AppAvailabilityRegistry:
    """Checks whether supported desktop applications appear to be installed."""

    custom_paths: dict[str, list[Path]] = field(default_factory=dict)

    def check_app(self, app_name: str) -> dict[str, Any]:
        """Return structured availability information for one app."""
        normalized = app_name.lower()
        executable_names = KNOWN_EXECUTABLES.get(normalized, [])
        path_hit = self._find_path_hit(normalized, executable_names)
        return {
            "app_name": normalized,
            "available": path_hit is not None,
            "detected_path": str(path_hit) if path_hit else None,
            "detection_method": "path_lookup" if path_hit else "not_found",
        }

    def check_many(self, app_names: list[str]) -> dict[str, Any]:
        """Check multiple apps and return a compact summary."""
        results = [self.check_app(name) for name in app_names]
        return {
            "results": results,
            "available_apps": [item["app_name"] for item in results if item["available"]],
            "missing_apps": [item["app_name"] for item in results if not item["available"]],
        }

    def _find_path_hit(self, app_name: str, executable_names: list[str]) -> Path | None:
        for custom_path in self.custom_paths.get(app_name, []):
            if custom_path.exists():
                return custom_path
        for executable in executable_names:
            resolved = shutil.which(executable)
            if resolved:
                return Path(resolved)
        for candidate in self._common_windows_locations(executable_names):
            if candidate.exists():
                return candidate
        return None

    def _common_windows_locations(self, executable_names: list[str]) -> list[Path]:
        program_files = Path("C:/Program Files")
        program_files_x86 = Path("C:/Program Files (x86)")
        local_app_data = Path.home() / "AppData/Local"
        candidates: list[Path] = []
        search_roots = [program_files, program_files_x86, local_app_data]
        for root in search_roots:
            for executable in executable_names:
                candidates.extend(
                    [
                        root / executable,
                        root / "Google/Chrome/Application" / executable,
                        root / "Microsoft/Edge/Application" / executable,
                        root / "Microsoft VS Code" / executable,
                        root / "Microsoft Office/root/Office16" / executable,
                        root / "Programs/Microsoft VS Code" / executable,
                        root / "Microsoft/Teams/current" / executable,
                    ]
                )
        return candidates
