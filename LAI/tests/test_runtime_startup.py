"""Startup bootstrap tests for zero-command LAI launch."""

from __future__ import annotations

import os
import unittest
from pathlib import Path

from LAI.runtime.windows_startup import ensure_startup_launcher
from LAI.tests import workspace_temp_path


class RuntimeStartupTests(unittest.TestCase):
    def test_ensure_startup_launcher_creates_bat(self) -> None:
        temp_dir = Path(workspace_temp_path())
        appdata = temp_dir / "appdata"
        original = os.environ.get("APPDATA")
        os.environ["APPDATA"] = str(appdata)
        try:
            launcher = ensure_startup_launcher(temp_dir)
            self.assertIsNotNone(launcher)
            assert launcher is not None
            self.assertTrue(launcher.exists())
            content = launcher.read_text(encoding="utf-8")
            self.assertIn("LAI.runtime.desktop_launcher --profile lai --no-open", content)
        finally:
            if original is None:
                os.environ.pop("APPDATA", None)
            else:
                os.environ["APPDATA"] = original


if __name__ == "__main__":
    unittest.main()
