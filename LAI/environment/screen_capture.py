"""Screen capture placeholder."""

from __future__ import annotations

from dataclasses import dataclass
from time import time


@dataclass
class ScreenCapture:
    """Supplies metadata that stands in for a captured frame."""

    width: int = 1280
    height: int = 720
    source: str = "virtual"

    def capture(self) -> dict[str, object]:
        return {
            "width": self.width,
            "height": self.height,
            "channels": 3,
            "timestamp": time(),
            "source": self.source,
        }
