"""Pattern discovery from stored memories."""

from __future__ import annotations

from collections import Counter
from typing import Any


class PatternDiscovery:
    """Summarizes repeated actions in memory."""

    def analyze(self, memories: list[dict[str, Any]]) -> dict[str, Any]:
        actions = [entry.get("action", {}).get("type", "unknown") for entry in memories]
        rewards = [float(entry.get("result", {}).get("reward", 0)) for entry in memories]
        successful_actions = [
            entry.get("action", {}).get("type", "unknown")
            for entry in memories
            if float(entry.get("result", {}).get("reward", 0)) > 0
        ]
        failed_actions = [
            entry.get("action", {}).get("type", "unknown")
            for entry in memories
            if float(entry.get("result", {}).get("reward", 0)) < 0
        ]
        emotional_peaks = self._emotional_peaks(memories)
        if not actions:
            return {
                "dominant_action": None,
                "samples": 0,
                "average_reward": 0.0,
                "best_action": None,
                "risky_action": None,
                "emotional_peaks": emotional_peaks,
            }
        counter = Counter(actions)
        action, count = counter.most_common(1)[0]
        best_action = Counter(successful_actions).most_common(1)[0][0] if successful_actions else None
        risky_action = Counter(failed_actions).most_common(1)[0][0] if failed_actions else None
        average_reward = round(sum(rewards) / len(rewards), 3) if rewards else 0.0
        return {
            "dominant_action": action,
            "samples": count,
            "average_reward": average_reward,
            "best_action": best_action,
            "risky_action": risky_action,
            "emotional_peaks": emotional_peaks,
        }

    def extract_themes(self, memories: list[dict[str, Any]], limit: int = 3) -> list[str]:
        themes = []
        entities = Counter()
        missions = Counter()
        for memory in memories:
            for entity in memory.get("state", {}).get("entities", []):
                entities[entity.get("type", "unknown")] += 1
            mission = memory.get("mission", {}).get("name")
            if mission:
                missions[mission] += 1
        for name, count in entities.most_common(limit):
            themes.append("Repeated encounters with {0} ({1})".format(name, count))
        for name, count in missions.most_common(limit):
            themes.append("Recurring mission pressure around {0} ({1})".format(name, count))
        return themes[:limit]

    def generate_insights(self, analysis: dict[str, Any]) -> list[str]:
        insights = []
        if analysis.get("best_action"):
            insights.append("Successful outcomes often follow {0}".format(analysis["best_action"]))
        if analysis.get("risky_action"):
            insights.append("Repeated failures suggest caution around {0}".format(analysis["risky_action"]))
        if analysis.get("average_reward", 0.0) > 4:
            insights.append("Current behavior trend is strongly positive")
        elif analysis.get("average_reward", 0.0) < 0:
            insights.append("Recent behavior trend is unstable and may need adaptation")
        return insights

    def _emotional_peaks(self, memories: list[dict[str, Any]]) -> dict[str, float]:
        peaks: dict[str, float] = {}
        for memory in memories:
            emotions = memory.get("emotion", {})
            for name, value in emotions.items():
                peaks[name] = max(peaks.get(name, 0.0), float(value))
        return peaks
