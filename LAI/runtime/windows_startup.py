"""Windows startup integration for zero-command LAI launch."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def ensure_startup_launcher(project_root: Path) -> Path | None:
    """Create/update a Startup folder launcher so LAI starts at login."""
    appdata = os.environ.get("APPDATA")
    if not appdata:
        return None
    startup_dir = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
    startup_dir.mkdir(parents=True, exist_ok=True)
    launcher_path = startup_dir / "LAI_Autostart.bat"
    python_exe = Path(sys.executable)
    content = (
        "@echo off\n"
        "cd /d \"{root}\"\n"
        "start \"LAI\" /min \"{python}\" -m LAI.runtime.desktop_launcher --profile lai --no-open\n"
    ).format(root=str(project_root), python=str(python_exe))
    launcher_path.write_text(content, encoding="utf-8")
    return launcher_path
