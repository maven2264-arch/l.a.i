"""Short-term memory storage."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ShortTermMemory:
    """Stores recent events with a fixed capacity."""

    capacity: int
    entries: deque[dict[str, Any]] = field(init=False)

    def __post_init__(self) -> None:
        self.entries = deque(maxlen=self.capacity)

    def add(self, event: dict[str, Any]) -> None:
        self.entries.append(event)

    def snapshot(self) -> list[dict[str, Any]]:
        return list(self.entries)

    def is_full(self) -> bool:
        return len(self.entries) == self.capacity
