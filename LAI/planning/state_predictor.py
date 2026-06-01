"""Simple forward-state predictor for planning."""

from __future__ import annotations

from typing import Any


class StatePredictor:
    """Predicts a coarse next-state estimate for candidate actions."""

    def predict(self, state: dict[str, Any], action: dict[str, Any]) -> dict[str, Any]:
        predicted = dict(state)
        predicted["inventory"] = dict(state.get("inventory", {}))
        predicted["entities"] = [dict(entity) for entity in state.get("entities", [])]
        predicted["daily_needs"] = dict(state.get("daily_needs", {}))
        predicted["status"] = action.get("type", "idle")
        action_type = action.get("type")
        if action_type == "collect_resource":
            predicted["inventory"]["wood"] = predicted["inventory"].get("wood", 0) + 1
        elif action_type == "retreat":
            for entity in predicted["entities"]:
                entity["distance"] = float(entity.get("distance", 10)) + 2.0
        elif action_type == "engage_enemy":
            for entity in predicted["entities"]:
                entity["distance"] = max(1.0, float(entity.get("distance", 10)) - 2.0)
        elif action_type == "sleep":
            predicted["status"] = "sleeping"
            predicted["daily_needs"]["comfort"] = min(1.0, float(predicted["daily_needs"].get("comfort", 0.6)) + 0.15)
        elif action_type == "eat":
            predicted["daily_needs"]["hunger"] = max(0.0, float(predicted["daily_needs"].get("hunger", 0.5)) - 0.25)
        elif action_type == "drink":
            predicted["daily_needs"]["thirst"] = max(0.0, float(predicted["daily_needs"].get("thirst", 0.5)) - 0.25)
        elif action_type in {"socialize", "help_person", "play"}:
            predicted["daily_needs"]["social"] = max(0.0, float(predicted["daily_needs"].get("social", 0.5)) - 0.2)
        return predicted
