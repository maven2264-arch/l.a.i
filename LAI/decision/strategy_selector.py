"""Strategy selection helpers."""

from __future__ import annotations

from typing import Any


class StrategySelector:
    """Maps emotional state to broad tactical styles."""

    def select(self, emotions: dict[str, float], mission: dict[str, Any] | None = None) -> str:
        mission_name = (mission or {}).get("name", "")
        confidence = emotions.get("confidence", 0.0)
        focus = emotions.get("focus", 0.0)
        if emotions.get("anger", 0.0) > 0.6:
            return "aggressive"
        if emotions.get("regret", 0.0) > 0.5:
            return "defensive"
        if mission_name in {"survive_night", "defend_base"} and focus >= 0.55:
            return "survival"
        if confidence > 0.6 and focus > 0.55:
            return "strategic"
        return "balanced"
