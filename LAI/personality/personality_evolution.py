"""Experience-driven personality evolution."""

from __future__ import annotations

from typing import Any


class PersonalityEvolution:
    """Turns behavior patterns into slowly changing personality traits."""

    def evolve(
        self,
        traits: dict[str, float],
        memories: list[dict[str, Any]],
        reflection: dict[str, Any],
    ) -> dict[str, float]:
        evolved = dict(traits)
        recent = memories[-10:]
        for memory in recent:
            action = memory.get("action", {}).get("type")
            reward = float(memory.get("result", {}).get("reward", 0))
            if action == "engage_enemy":
                evolved["aggressive"] = self._adjust(evolved.get("aggressive", 0.5), 0.02 if reward >= 0 else -0.01)
            if action in {"explore", "generate_idea", "study", "observe", "ask_self", "research_deeper"}:
                evolved["curious"] = self._adjust(evolved.get("curious", 0.5), 0.03)
                evolved["analytical"] = self._adjust(evolved.get("analytical", 0.5), 0.02)
            if action in {"retreat", "seek_shelter"}:
                evolved["cautious"] = self._adjust(evolved.get("cautious", 0.5), 0.02)
            if action in {"collect_resource", "craft_plan", "reuse_successful_pattern", "work"}:
                evolved["persistence"] = self._adjust(evolved.get("persistence", 0.5), 0.02)
            if action in {"help_person", "socialize", "state_opinion"} and reward >= 0:
                evolved["empathetic"] = self._adjust(evolved.get("empathetic", 0.5), 0.02)

        strategy_focus = reflection.get("strategy_shift", {}).get("focus")
        if strategy_focus == "reinforce_success":
            evolved["persistence"] = self._adjust(evolved.get("persistence", 0.5), 0.02)
        if strategy_focus == "avoid_repetition":
            evolved["cautious"] = self._adjust(evolved.get("cautious", 0.5), 0.02)
        return evolved

    def _adjust(self, current: float, delta: float) -> float:
        return max(0.0, min(1.0, round(current + delta, 3)))
