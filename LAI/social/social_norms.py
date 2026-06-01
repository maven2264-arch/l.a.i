"""Learns lightweight social norms from repeated interaction."""

from __future__ import annotations

from typing import Any


class SocialNormLearner:
    """Tracks learned expectations around social behavior."""

    def __init__(self) -> None:
        self.norms = {
            "reciprocity": 0.5,
            "politeness": 0.5,
            "honesty": 0.5,
            "helpfulness": 0.5,
        }

    def update(
        self,
        action: dict[str, Any],
        result: dict[str, Any],
        social_model: dict[str, Any],
    ) -> dict[str, float]:
        action_type = action.get("type")
        reward = float(result.get("reward", 0.0))
        if action_type in {"help_person", "trade", "play", "socialize", "ask_others"} and reward >= 0:
            self.norms["reciprocity"] = self._blend(self.norms["reciprocity"], 0.65)
            self.norms["helpfulness"] = self._blend(self.norms["helpfulness"], 0.68)
        if action_type in {"speak", "state_opinion", "ask_others"}:
            self.norms["politeness"] = self._blend(
                self.norms["politeness"],
                0.55 + (social_model.get("mind_readiness", 0.0) * 0.2),
            )
        if action_type == "lie":
            self.norms["honesty"] = self._blend(self.norms["honesty"], 0.35)
        elif reward >= 0:
            self.norms["honesty"] = self._blend(self.norms["honesty"], 0.58)
        return dict(self.norms)

    def norm_pressure(self) -> float:
        return round(sum(self.norms.values()) / len(self.norms), 3)

    @staticmethod
    def _blend(current: float, target: float) -> float:
        return round(max(0.0, min(1.0, (current * 0.82) + (target * 0.18))), 3)
