"""Simple theory-of-mind inference for social reasoning."""

from __future__ import annotations

from typing import Any


class TheoryOfMindEngine:
    """Infers likely mental and relational states of nearby people."""

    def infer(
        self,
        people: list[dict[str, Any]],
        relationships: dict[str, dict[str, float]],
        last_result: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not people:
            return {
                "people_models": [],
                "social_opportunity": 0.0,
                "relationship_intensity": 0.0,
                "support_signal": 0.0,
                "mind_readiness": 0.0,
            }
        models = []
        for person in people:
            name = person.get("name", person.get("type", "unknown"))
            relation = relationships.get(name, {"trust": 0.4, "familiarity": 0.3, "affection": 0.3})
            mood = person.get("mood", "neutral")
            openness = (float(person.get("sociability", 0.5)) + relation.get("familiarity", 0.3)) / 2
            support = (relation.get("trust", 0.4) + relation.get("affection", 0.3)) / 2
            likely_need = "conversation"
            if mood in {"sleepy", "sad", "tired"}:
                likely_need = "care"
            elif mood in {"busy", "focused"}:
                likely_need = "respect"
            elif mood in {"friendly", "talkative", "relaxed"}:
                likely_need = "connection"
            models.append(
                {
                    "name": name,
                    "mood": mood,
                    "openness": round(openness, 3),
                    "support": round(support, 3),
                    "likely_need": likely_need,
                }
            )
        avg_support = sum(model["support"] for model in models) / len(models)
        avg_open = sum(model["openness"] for model in models) / len(models)
        last_social = 0.0
        if last_result:
            last_social = 0.08 if last_result.get("social", {}).get("people_count", 0) else 0.0
        return {
            "people_models": models,
            "social_opportunity": round(avg_open, 3),
            "relationship_intensity": round(avg_support, 3),
            "support_signal": round(avg_support + last_social, 3),
            "mind_readiness": round(min(1.0, (avg_open + avg_support) / 2), 3),
        }
