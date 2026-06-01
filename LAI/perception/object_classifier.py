"""Lightweight object and threat classification."""

from __future__ import annotations

from typing import Any


class ObjectClassifier:
    """Classifies perceived entities and estimates their threat level."""

    HOSTILE_TYPES = {"zombie", "skeleton", "spider", "creeper"}
    RESOURCE_TYPES = {"oak_log", "stone", "iron_ore", "berry_bush"}

    def classify_entities(self, entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
        classified = []
        for entity in entities:
            item = dict(entity)
            entity_type = item.get("type", "unknown")
            item["classification"] = "hostile" if entity_type in self.HOSTILE_TYPES else "neutral"
            item["estimated_threat"] = self._estimate_threat(item)
            classified.append(item)
        return classified

    def classify_blocks(self, blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        classified = []
        for block in blocks:
            item = dict(block)
            item["classification"] = (
                "resource" if item.get("type", "unknown") in self.RESOURCE_TYPES else "terrain"
            )
            classified.append(item)
        return classified

    def classify_people(self, people: list[dict[str, Any]]) -> list[dict[str, Any]]:
        classified: list[dict[str, Any]] = []
        for person in people:
            item = dict(person)
            mood = str(item.get("mood", "neutral")).lower()
            role = str(item.get("role", "person")).lower()
            item["face_expression"] = self._face_expression(mood)
            item["posture"] = self._posture(mood, role)
            item["social_readability"] = self._social_readability(item)
            item["comfort_signal"] = self._comfort_signal(item)
            classified.append(item)
        return classified

    def summarize_social_signals(self, people: list[dict[str, Any]]) -> dict[str, Any]:
        if not people:
            return {
                "average_comfort_signal": 0.5,
                "average_social_readability": 0.0,
                "dominant_expression": "none",
                "dominant_posture": "none",
                "body_language_tension": 0.0,
            }
        expressions: dict[str, int] = {}
        postures: dict[str, int] = {}
        comfort = 0.0
        readability = 0.0
        tension = 0.0
        for person in people:
            expression = str(person.get("face_expression", "neutral"))
            posture = str(person.get("posture", "balanced"))
            expressions[expression] = expressions.get(expression, 0) + 1
            postures[posture] = postures.get(posture, 0) + 1
            comfort += float(person.get("comfort_signal", 0.5))
            readability += float(person.get("social_readability", 0.0))
            if posture in {"tense", "guarded", "withdrawn"}:
                tension += 0.2
        return {
            "average_comfort_signal": round(comfort / len(people), 3),
            "average_social_readability": round(readability / len(people), 3),
            "dominant_expression": max(expressions, key=expressions.get),
            "dominant_posture": max(postures, key=postures.get),
            "body_language_tension": round(min(1.0, tension), 3),
        }

    def summarize_threats(self, entities: list[dict[str, Any]]) -> dict[str, Any]:
        if not entities:
            return {"threat_level": 0.0, "hostiles": 0, "closest_threat_distance": None}
        hostiles = [entity for entity in entities if entity.get("classification") == "hostile"]
        closest = min((float(entity.get("distance", 99)) for entity in entities), default=99.0)
        aggregate = sum(float(entity.get("estimated_threat", 0.0)) for entity in entities)
        return {
            "threat_level": round(min(1.0, aggregate / max(1, len(entities))), 3),
            "hostiles": len(hostiles),
            "closest_threat_distance": closest,
        }

    def _estimate_threat(self, entity: dict[str, Any]) -> float:
        distance = float(entity.get("distance", 10.0))
        base_threat = float(entity.get("threat", 0.2))
        classification_bonus = 0.25 if entity.get("type") in self.HOSTILE_TYPES else 0.0
        distance_pressure = max(0.0, (12.0 - distance) / 15.0)
        return round(min(1.0, base_threat + classification_bonus + distance_pressure), 3)

    @staticmethod
    def _face_expression(mood: str) -> str:
        if mood in {"friendly", "calm", "relaxed", "talkative"}:
            return "open"
        if mood in {"busy", "focused", "formal"}:
            return "concentrated"
        if mood in {"sleepy", "sad", "hurt"}:
            return "low_energy"
        if mood in {"alert", "nervous", "afraid"}:
            return "tense"
        if mood in {"dreamy", "inspired", "playful"}:
            return "animated"
        return "neutral"

    @staticmethod
    def _posture(mood: str, role: str) -> str:
        if role in {"guard", "soldier"} or mood in {"alert", "busy"}:
            return "guarded"
        if mood in {"friendly", "relaxed", "talkative"}:
            return "open"
        if mood in {"sleepy", "sad"}:
            return "withdrawn"
        if mood in {"focused", "formal"}:
            return "upright"
        if mood in {"nervous", "afraid"}:
            return "tense"
        return "balanced"

    @staticmethod
    def _social_readability(person: dict[str, Any]) -> float:
        sociability = float(person.get("sociability", 0.5))
        distance = float(person.get("distance", 8.0))
        return round(max(0.0, min(1.0, sociability - (distance / 20.0) + 0.25)), 3)

    @staticmethod
    def _comfort_signal(person: dict[str, Any]) -> float:
        expression = str(person.get("face_expression", "neutral"))
        posture = str(person.get("posture", "balanced"))
        score = 0.5
        if expression in {"open", "animated"}:
            score += 0.15
        if expression in {"tense", "low_energy"}:
            score -= 0.12
        if posture in {"open", "upright"}:
            score += 0.1
        if posture in {"guarded", "tense", "withdrawn"}:
            score -= 0.12
        return round(max(0.0, min(1.0, score)), 3)
