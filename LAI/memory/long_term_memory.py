"""Long-term memory storage."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class LongTermMemory:
    """Stores significant events intended to persist across sessions."""

    capacity: int = 200
    entries: list[dict[str, Any]] = field(default_factory=list)

    def add(self, event: dict[str, Any]) -> None:
        if len(self.entries) >= self.capacity:
            self.entries.pop(0)
        self.entries.append(event)

    def snapshot(self) -> list[dict[str, Any]]:
        return list(self.entries)
