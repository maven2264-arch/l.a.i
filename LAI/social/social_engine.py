"""Relationship and social reasoning support."""

from __future__ import annotations

from typing import Any


class SocialEngine:
    """Tracks social trust, familiarity, and conversational intent."""

    def update_relationships(
        self,
        relationships: dict[str, dict[str, float]],
        people: list[dict[str, Any]],
        action: dict[str, Any],
        result: dict[str, Any],
    ) -> dict[str, dict[str, float]]:
        updated = {
            name: dict(values)
            for name, values in relationships.items()
        }
        social_actions = {"ask_others", "state_opinion", "argue", "speak", "help_person", "play"}
        if action.get("type") not in social_actions:
            return updated
        reward = float(result.get("reward", 0))
        for person in people:
            name = person.get("name", person.get("type", "unknown"))
            profile = updated.setdefault(name, {"trust": 0.5, "familiarity": 0.3, "affection": 0.3})
            profile["familiarity"] = self._clamp(profile["familiarity"] + 0.06)
            if reward >= 0:
                profile["trust"] = self._clamp(profile["trust"] + 0.05)
                profile["affection"] = self._clamp(profile["affection"] + 0.04)
            else:
                profile["trust"] = self._clamp(profile["trust"] - 0.05)
        return updated

    def summarize_social_field(
        self,
        people: list[dict[str, Any]],
        relationships: dict[str, dict[str, float]],
    ) -> dict[str, Any]:
        if not people:
            return {"people_count": 0, "closest_person": None, "social_pull": 0.0, "social_complexity": 0.0}
        closest = min(people, key=lambda person: float(person.get("distance", 99)))
        pull = 0.0
        complexity = 0.0
        for person in people:
            name = person.get("name", person.get("type", "unknown"))
            trust = relationships.get(name, {}).get("trust", 0.4)
            sociability = float(person.get("sociability", 0.5))
            pull += (trust + sociability) / 2
            complexity += 0.2 + abs(trust - sociability) * 0.3
        return {
            "people_count": len(people),
            "closest_person": closest.get("name", closest.get("type")),
            "social_pull": round(min(1.0, pull / max(1, len(people))), 3),
            "social_complexity": round(min(1.0, complexity / max(1, len(people))), 3),
        }

    def choose_social_focus(
        self,
        people: list[dict[str, Any]],
        relationships: dict[str, dict[str, float]],
    ) -> dict[str, Any]:
        if not people:
            return {"target": None, "mode": "none"}
        ranked = []
        for person in people:
            name = person.get("name", person.get("type", "unknown"))
            relation = relationships.get(name, {"trust": 0.4, "familiarity": 0.3, "affection": 0.3})
            score = relation["trust"] + relation["familiarity"] + relation["affection"]
            ranked.append((score, person))
        ranked.sort(key=lambda item: item[0], reverse=True)
        target = ranked[0][1]
        mode = "friendly" if ranked[0][0] >= 1.4 else "careful"
        return {"target": target.get("name", target.get("type")), "mode": mode}

    def _clamp(self, value: float) -> float:
        return max(0.0, min(1.0, round(value, 3)))
