"""Desktop launcher tests."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from LAI.runtime.desktop_launcher import board_url, launch_desktop, runtime_command, state_url


class DesktopLauncherTests(unittest.TestCase):
    def test_state_url_contains_profile(self) -> None:
        self.assertEqual(state_url("lai"), "http://127.0.0.1:8765/state?profile=lai")

    def test_board_url_points_to_index_html(self) -> None:
        url = board_url(Path("C:/demo/project"))
        self.assertTrue(url.endswith("/index.html"))

    def test_runtime_command_uses_main_module(self) -> None:
        command = runtime_command("bai")
        self.assertEqual(command[-3:], ["--profile", "bai", "--always-on"])
        self.assertIn("LAI.main", command)

    @patch("LAI.runtime.desktop_launcher.webbrowser.open")
    @patch("LAI.runtime.desktop_launcher.wait_for_runtime", return_value=True)
    @patch("LAI.runtime.desktop_launcher.start_runtime")
    @patch("LAI.runtime.desktop_launcher.runtime_ready", return_value=False)
    def test_launch_desktop_starts_runtime_when_missing(
        self,
        runtime_ready_mock,
        start_runtime_mock,
        wait_mock,
        web_open_mock,
    ) -> None:
        result = launch_desktop(profile="lai", project_root=Path("C:/demo/project"))
        self.assertTrue(result["started_runtime"])
        self.assertTrue(result["board_url"].endswith("/index.html"))
        self.assertEqual(result["profile"], "lai")
        runtime_ready_mock.assert_called()
        start_runtime_mock.assert_called_once()
        wait_mock.assert_called_once()
        web_open_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()
