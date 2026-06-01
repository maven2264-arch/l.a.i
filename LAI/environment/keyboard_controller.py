"""Keyboard control placeholder."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class KeyboardController:
    """Records high-level keyboard-style movement commands."""

    history: list[dict[str, Any]] = field(default_factory=list)

    def press(self, key: str, duration: float = 0.1) -> dict[str, Any]:
        event = {"device": "keyboard", "key": key, "duration": duration}
        self.history.append(event)
        self.history = self.history[-50:]
        return event

    def move_vector(self, dx: int, dz: int) -> list[dict[str, Any]]:
        commands = []
        if dx > 0:
            commands.append(self.press("D", duration=0.2))
        elif dx < 0:
            commands.append(self.press("A", duration=0.2))
        if dz > 0:
            commands.append(self.press("W", duration=0.2))
        elif dz < 0:
            commands.append(self.press("S", duration=0.2))
        return commands
