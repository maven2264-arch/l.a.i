"""Structured UI automation helpers for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

from LAI.environment.keyboard_controller import KeyboardController
from LAI.environment.mouse_controller import MouseController
from LAI.environment.screen_capture import ScreenCapture


@dataclass(slots=True)
class UIAutomationSession:
    """Builds reusable UI action records and screenshot artifacts."""

    workspace_root: Path
    keyboard: KeyboardController = field(default_factory=KeyboardController)
    mouse: MouseController = field(default_factory=MouseController)
    capture: ScreenCapture = field(default_factory=ScreenCapture)
    screenshots_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        self.screenshots_dir = self.workspace_root / "screenshots"
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    def focus_window(self, title: str) -> dict[str, Any]:
        """Return a structured focus-window action."""
        return {
            "action": "focus_window",
            "window_title": title,
            "status": "planned",
        }

    def wait_for_window(self, title: str, timeout_seconds: int = 15) -> dict[str, Any]:
        """Return a structured wait action for a window or app."""
        return {
            "action": "wait_for_window",
            "window_title": title,
            "timeout_seconds": timeout_seconds,
            "status": "planned",
        }

    def click(self, x: int, y: int, button: str = "left") -> dict[str, Any]:
        """Record a click action with screen coordinates."""
        mouse_event = self.mouse.click(button=button)
        return {
            "action": "click",
            "x": x,
            "y": y,
            "button": button,
            "device_event": mouse_event,
            "status": "planned",
        }

    def type_text(self, text: str, submit: bool = False) -> dict[str, Any]:
        """Record a text-entry action using keyboard events."""
        events = [self.keyboard.press(key=character.upper() if character.isalpha() else character, duration=0.03) for character in text]
        if submit:
            events.append(self.keyboard.press("ENTER", duration=0.05))
        return {
            "action": "type_text",
            "text": text,
            "submit": submit,
            "device_events": events,
            "status": "planned",
        }

    def wait(self, duration_seconds: float) -> dict[str, Any]:
        """Return a structured wait action."""
        return {
            "action": "wait",
            "duration_seconds": duration_seconds,
            "status": "planned",
        }

    def capture_screenshot(self, label: str) -> dict[str, Any]:
        """Persist screenshot metadata as a placeholder artifact."""
        safe_label = "".join(character if character.isalnum() else "_" for character in label.lower()).strip("_") or "capture"
        screenshot_path = self.screenshots_dir / "{0}_{1}.json".format(safe_label, uuid4().hex[:8])
        metadata = self.capture.capture()
        payload = {
            "label": label,
            "path": str(screenshot_path),
            "frame": metadata,
        }
        screenshot_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload

    def build_sequence(self, actions: list[dict[str, Any]]) -> dict[str, Any]:
        """Wrap a list of UI actions into a single workflow object."""
        return {
            "workflow_type": "ui_automation",
            "step_count": len(actions),
            "actions": actions,
        }
