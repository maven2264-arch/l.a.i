"""Windows app control utilities with safe fallbacks."""

from __future__ import annotations

import os
import subprocess
import urllib.parse
from dataclasses import dataclass, field
from typing import Any


@dataclass
class WindowsAppController:
    """Open apps/URLs and provide basic automation capabilities."""

    enabled: bool = True
    known_apps: dict[str, str] = field(
        default_factory=lambda: {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe",
            "word": "winword.exe",
            "excel": "excel.exe",
            "powerpoint": "powerpnt.exe",
            "outlook": "outlook.exe",
            "vscode": "Code.exe",
            "chrome": "chrome.exe",
            "edge": "msedge.exe",
        }
    )

    def open_app(self, app_name: str) -> dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled", "message": "App control is disabled."}
        clean = (app_name or "").strip().lower()
        if not clean:
            return {"status": "error", "message": "No app name provided."}
        target = self.known_apps.get(clean, app_name)
        try:
            subprocess.Popen([target], shell=False)  # noqa: S603
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": str(exc), "target": target}
        return {"status": "ok", "action": "open_app", "target": target}

    def open_url(self, url: str) -> dict[str, Any]:
        if not self.enabled:
            return {"status": "disabled", "message": "App control is disabled."}
        clean = (url or "").strip()
        if not clean:
            return {"status": "error", "message": "No URL provided."}
        if not clean.startswith(("http://", "https://")):
            if " " in clean or "." not in clean:
                clean = "https://www.bing.com/search?q={0}".format(urllib.parse.quote_plus(clean))
            else:
                clean = "https://" + clean
        try:
            os.startfile(clean)  # type: ignore[attr-defined]
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "message": str(exc), "target": clean}
        return {"status": "ok", "action": "open_url", "target": clean}
