"""Dream and reflection system."""

from __future__ import annotations

from typing import Any

from LAI.memory.memory_store import MemoryStore
from LAI.reflection.pattern_discovery import PatternDiscovery


class DreamCycle:
    """Analyzes memories during idle moments."""

    def __init__(self) -> None:
        self.discovery = PatternDiscovery()

    def reflect(self, memory_store: MemoryStore) -> dict[str, Any]:
        memories = memory_store.short_term.snapshot() + memory_store.long_term.snapshot()
        analysis = self.discovery.analyze(memories)
        themes = self.discovery.extract_themes(memories)
        insights = self.discovery.generate_insights(analysis)
        return {
            "analysis": analysis,
            "themes": themes,
            "insights": insights,
            "dream_state": self._dream_state(analysis),
            "strategy_shift": self._strategy_shift(analysis),
            "idea_seed": self._idea_seed(themes, analysis),
        }

    def _dream_state(self, analysis: dict[str, Any]) -> str:
        if analysis.get("average_reward", 0.0) < 0:
            return "restless"
        if analysis.get("best_action") and analysis.get("samples", 0) >= 2:
            return "integrative"
        return "light"

    def _strategy_shift(self, analysis: dict[str, Any]) -> dict[str, Any]:
        if analysis.get("risky_action"):
            return {
                "focus": "avoid_repetition",
                "action": analysis["risky_action"],
                "reason": "Repeated negative outcomes detected",
            }
        if analysis.get("best_action"):
            return {
                "focus": "reinforce_success",
                "action": analysis["best_action"],
                "reason": "Repeated positive outcomes detected",
            }
        return {"focus": "observe", "action": None, "reason": "Not enough consistent experience"}

    def _idea_seed(self, themes: list[str], analysis: dict[str, Any]) -> str:
        if themes and analysis.get("best_action"):
            return "Combine {0} with {1}".format(analysis["best_action"], themes[0].lower())
        if analysis.get("risky_action"):
            return "Find a safer alternative to {0}".format(analysis["risky_action"])
        return "Explore a new pattern and compare the result"
