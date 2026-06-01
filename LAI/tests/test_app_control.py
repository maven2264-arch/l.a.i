"""Windows app control unit tests."""

from __future__ import annotations

import unittest

from LAI.automation.windows_app_controller import WindowsAppController


class AppControlTests(unittest.TestCase):
    def test_open_app_disabled(self) -> None:
        controller = WindowsAppController(enabled=False)
        result = controller.open_app("notepad")
        self.assertEqual(result["status"], "disabled")

    def test_open_url_disabled(self) -> None:
        controller = WindowsAppController(enabled=False)
        result = controller.open_url("example.com")
        self.assertEqual(result["status"], "disabled")


if __name__ == "__main__":
    unittest.main()
