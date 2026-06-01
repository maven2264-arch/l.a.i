"""Simple state encoding utilities."""

from __future__ import annotations

from typing import Any


class StateEncoder:
    """Converts environment dictionaries into basic comparable vectors."""

    def encode(self, state: dict[str, Any]) -> list[float]:
        inventory = state.get("inventory", {})
        entities = state.get("entities", [])
        return [
            float(len(inventory)),
            float(sum(inventory.values())) if inventory else 0.0,
            float(len(entities)),
            1.0 if state.get("time") == "night" else 0.0,
            float(state.get("threat_level", 0.0)),
            1.0 if state.get("environment") == "minecraft" else 0.0,
        ]
