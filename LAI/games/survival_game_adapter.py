"""Survival-game adapter placeholder."""

from __future__ import annotations


class SurvivalGameAdapter:
    """Translates a survival-game style world into LAI state."""

    def __init__(self) -> None:
        self.world_state = {
            "supported": True,
            "environment": "survival",
            "player_position": (5, 65, 2),
            "inventory": {"water": 1, "food": 2},
            "entities": [{"type": "wolf", "distance": 6, "threat": 0.5}],
            "blocks": [{"type": "berry_bush", "distance": 1}],
            "items": [{"type": "campfire", "count": 1}],
            "status": "surviving",
            "view_direction": {"yaw": 90.0, "pitch": 0.0},
            "speech_log": [],
        }

    def read_state(self) -> dict[str, object]:
        return dict(self.world_state)

    def apply_action(self, action: dict[str, object], result: dict[str, object]) -> dict[str, object]:
        self.world_state["status"] = action.get("type", "surviving")
        return dict(self.world_state)
