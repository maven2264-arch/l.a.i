"""Sandbox safeguards for runtime startup."""

from __future__ import annotations

from dataclasses import dataclass

from LAI.config.settings import Settings


@dataclass
class SandboxEnvironment:
    """Ensures required directories exist before runtime starts."""

    settings: Settings

    def prepare(self) -> None:
        self.settings.data_dir.mkdir(parents=True, exist_ok=True)
