"""Kill switch support."""

from __future__ import annotations

from dataclasses import dataclass

from LAI.config.settings import Settings


@dataclass
class KillSwitch:
    """Triggers a graceful shutdown when the hidden control file exists."""

    settings: Settings

    def should_shutdown(self) -> bool:
        return (self.settings.project_root / self.settings.kill_switch_file).exists()
