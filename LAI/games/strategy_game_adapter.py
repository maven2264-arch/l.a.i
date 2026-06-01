"""Strategy-game adapter placeholder."""

from __future__ import annotations


class StrategyGameAdapter:
    """Translates a strategy-game style world into LAI state."""

    def __init__(self) -> None:
        self.world_state = {
            "supported": True,
            "environment": "strategy",
            "player_position": (0, 0, 0),
            "inventory": {"food": 20, "wood": 10},
            "entities": [{"type": "enemy_scout", "distance": 9, "threat": 0.6}],
            "blocks": [{"type": "forest_tile", "distance": 2}],
            "items": [{"type": "map_scroll", "count": 1}],
            "status": "planning",
            "view_direction": {"yaw": 0.0, "pitch": 0.0},
            "speech_log": [],
        }

    def read_state(self) -> dict[str, object]:
        return dict(self.world_state)

    def apply_action(self, action: dict[str, object], result: dict[str, object]) -> dict[str, object]:
        self.world_state["status"] = action.get("type", "planning")
        return dict(self.world_state)
