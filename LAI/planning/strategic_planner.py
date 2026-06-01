"""Multi-step strategic planning support."""

from __future__ import annotations

from typing import Any

from LAI.planning.state_predictor import StatePredictor


class StrategicPlanner:
    """Builds short multi-step plans from candidate actions."""

    def __init__(self, depth: int = 3) -> None:
        self.depth = depth
        self.predictor = StatePredictor()

    def build_plan(
        self,
        state: dict[str, Any],
        mission: dict[str, Any],
        candidates: list[dict[str, Any]],
        body_state: dict[str, Any] | None = None,
        social_model: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        body_state = body_state or {}
        social_model = social_model or {}
        scored = []
        for action in candidates:
            predicted = self.predictor.predict(state, action)
            value = self._state_value(predicted, mission, body_state, social_model)
            follow_up = self._follow_up(predicted, mission)
            scored.append(
                {
                    "root_action": action.get("type"),
                    "predicted_value": round(value, 3),
                    "follow_up": follow_up,
                    "steps": [action.get("type"), follow_up],
                }
            )
        scored.sort(key=lambda item: item["predicted_value"], reverse=True)
        best = scored[0] if scored else {"root_action": None, "predicted_value": 0.0, "steps": []}
        return {
            "best_sequence": best.get("steps", []),
            "best_action": best.get("root_action"),
            "plan_score": best.get("predicted_value", 0.0),
            "alternatives": scored[: self.depth],
        }

    def _state_value(
        self,
        predicted: dict[str, Any],
        mission: dict[str, Any],
        body_state: dict[str, Any],
        social_model: dict[str, Any],
    ) -> float:
        inventory_score = sum(float(value) for value in predicted.get("inventory", {}).values()) * 0.1
        threat_penalty = sum(
            max(0.0, (8.0 - float(entity.get("distance", 8.0))) / 10.0)
            for entity in predicted.get("entities", [])
        )
        mission_bonus = 0.3 if mission.get("name") in predicted.get("status", "") else 0.0
        need_bonus = 0.0
        daily_needs = predicted.get("daily_needs", {})
        if mission.get("name") == "self_care":
            need_bonus += max(
                0.0,
                0.3 - float(daily_needs.get("hunger", 0.4)) * 0.15 - float(daily_needs.get("thirst", 0.4)) * 0.15
            )
            need_bonus += max(0.0, 0.2 - body_state.get("strain", 0.0) * 0.1)
        if mission.get("name") in {"social_contact", "build_community"}:
            need_bonus += social_model.get("social_opportunity", 0.0) * 0.2
        return inventory_score + mission_bonus + need_bonus - threat_penalty

    def _follow_up(self, predicted: dict[str, Any], mission: dict[str, Any]) -> str:
        environment = predicted.get("environment", "generic")
        if predicted.get("entities"):
            if mission.get("name") == "survive_night":
                return "go_home" if environment == "generic" else "seek_shelter"
            return "observe"
        inventory = predicted.get("inventory", {})
        if isinstance(inventory, dict) and (inventory.get("wood", 0) > 0 or inventory.get("stone", 0) > 0):
            return "craft_plan"
        if mission.get("name") == "daily_life":
            return "work"
        if mission.get("name") == "self_care":
            return "rest"
        return "explore"
