"""Mouse control placeholder."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class MouseController:
    """Records mouse-look and click commands."""

    history: list[dict[str, Any]] = field(default_factory=list)

    def click(self, button: str = "left") -> dict[str, Any]:
        event = {"device": "mouse", "button": button, "action": "click"}
        self.history.append(event)
        self.history = self.history[-50:]
        return event

    def look(self, yaw_delta: float = 0.0, pitch_delta: float = 0.0) -> dict[str, Any]:
        event = {
            "device": "mouse",
            "action": "look",
            "yaw_delta": yaw_delta,
            "pitch_delta": pitch_delta,
        }
        self.history.append(event)
        self.history = self.history[-50:]
        return event
