"""Soft resource limiting hooks."""

from __future__ import annotations

import os
from dataclasses import dataclass

from LAI.config.settings import Settings


@dataclass
class ResourceLimiter:
    """Performs lightweight runtime checks without OS-specific enforcement."""

    settings: Settings

    def check_limits(self) -> None:
        if os.getpid() <= 0:
            raise RuntimeError("Invalid process state detected")
