"""Configuration helpers for the LAI personal-agent workspace."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_LAYOUT = {
    "config": "config",
    "memory": "memory",
    "logs": "logs",
    "reports": "reports",
    "scripts": "scripts",
    "tasks": "tasks",
    "screenshots": "screenshots",
    "modules": "modules",
}


@dataclass(slots=True)
class PersonalAgentConfig:
    """Typed config for the personal-agent workspace shell."""

    root: Path
    agent_name: str = "LAI"
    dashboard_url: str = "http://127.0.0.1:8765/dashboard"
    snapshot_url: str = "http://127.0.0.1:8765/"
    default_browser: str = "chrome"
    supported_apps: list[str] = field(
        default_factory=lambda: [
            "chrome",
            "edge",
            "vscode",
            "word",
            "excel",
            "powerpoint",
            "outlook",
            "teams",
        ]
    )
    layout: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_LAYOUT))

    @classmethod
    def load(cls, root: Path) -> "PersonalAgentConfig":
        config_path = root / "config" / "agent_config.json"
        payload = json.loads(config_path.read_text(encoding="utf-8"))
        return cls(
            root=root,
            agent_name=payload.get("agent_name", "LAI"),
            dashboard_url=payload.get("dashboard_url", "http://127.0.0.1:8765/dashboard"),
            snapshot_url=payload.get("snapshot_url", "http://127.0.0.1:8765/"),
            default_browser=payload.get("default_browser", "chrome"),
            supported_apps=list(payload.get("supported_apps", [])),
            layout=dict(payload.get("layout", DEFAULT_LAYOUT)),
        )

    def save(self) -> None:
        config_dir = self.root / "config"
        config_dir.mkdir(parents=True, exist_ok=True)
        config_path = config_dir / "agent_config.json"
        config_path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    def ensure_layout(self) -> None:
        for relative_path in self.layout.values():
            (self.root / relative_path).mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "dashboard_url": self.dashboard_url,
            "snapshot_url": self.snapshot_url,
            "default_browser": self.default_browser,
            "supported_apps": list(self.supported_apps),
            "layout": dict(self.layout),
        }


def bootstrap_personal_agent_workspace(root: Path) -> PersonalAgentConfig:
    """Create the phase-2 workspace shell and persist default config."""
    config = PersonalAgentConfig(root=root)
    config.ensure_layout()
    config.save()
    return config
