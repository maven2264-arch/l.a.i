"""Associative memory utilities."""

from __future__ import annotations

from typing import Any

from LAI.embedding.state_encoder import StateEncoder


class AssociativeMemory:
    """Retrieves memories similar to the current encoded state."""

    def __init__(self) -> None:
        self.encoder = StateEncoder()

    def find_related(
        self,
        state: dict[str, Any],
        memories: list[dict[str, Any]],
        limit: int = 3,
        current_emotions: dict[str, float] | None = None,
    ) -> list[dict[str, Any]]:
        target = self.encoder.encode(state)
        current_emotions = current_emotions or {}
        ranked: list[tuple[float, dict[str, Any]]] = []
        for memory in memories:
            encoded = self.encoder.encode(memory.get("state", {}))
            vector_distance = sum(abs(a - b) for a, b in zip(target, encoded))
            emotion_distance = self._emotion_distance(current_emotions, memory.get("emotion", {}))
            time_distance = self._time_distance(state, memory.get("temporal_context", {}))
            salience = float(memory.get("salience", 0.0))
            reward = float(memory.get("result", {}).get("reward", 0))
            weighted_score = (
                vector_distance
                + (emotion_distance * 0.75)
                + (time_distance * 0.35)
                - (salience * 0.4)
                - (reward * 0.03)
            )
            ranked.append((weighted_score, memory))
        ranked.sort(key=lambda item: item[0])
        related = [memory for _, memory in ranked[:limit]]
        return [
            self._annotate_association(
                memory,
                state,
                current_emotions=current_emotions,
            )
            for memory in related
        ]

    def build_links(
        self, event: dict[str, Any], memories: list[dict[str, Any]], limit: int = 3
    ) -> list[dict[str, Any]]:
        related = self.find_related(
            event.get("state", {}),
            memories,
            limit=limit,
            current_emotions=event.get("emotion", {}),
        )
        links: list[dict[str, Any]] = []
        for memory in related:
            links.append(
                {
                    "time": memory.get("time"),
                    "action": memory.get("action", {}).get("type"),
                    "result": memory.get("result", {}).get("status"),
                }
            )
        return links

    def _annotate_association(
        self,
        memory: dict[str, Any],
        current_state: dict[str, Any],
        current_emotions: dict[str, float] | None = None,
    ) -> dict[str, Any]:
        annotated = dict(memory)
        overlap = self._emotion_overlap(current_emotions or {}, memory.get("emotion", {}))
        annotated["association"] = {
            "matched_time": current_state.get("time"),
            "matched_entities": len(current_state.get("entities", [])),
            "emotion_overlap": overlap,
            "memory_time": memory.get("temporal_context", {}).get("time"),
        }
        return annotated

    @staticmethod
    def _emotion_distance(current: dict[str, float], past: dict[str, float]) -> float:
        if not current or not past:
            return 0.3
        keys = set(current).intersection(past)
        if not keys:
            return 0.3
        total = sum(abs(float(current[key]) - float(past[key])) for key in keys)
        return total / len(keys)

    @staticmethod
    def _emotion_overlap(current: dict[str, float], past: dict[str, float]) -> float:
        if not current or not past:
            return 0.0
        keys = set(current).intersection(past)
        if not keys:
            return 0.0
        closeness = [1.0 - min(1.0, abs(float(current[key]) - float(past[key]))) for key in keys]
        return round(sum(closeness) / len(closeness), 3)

    @staticmethod
    def _time_distance(state: dict[str, Any], temporal: dict[str, Any]) -> float:
        if not temporal:
            return 0.5
        current_time = str(state.get("time", ""))
        memory_time = str(temporal.get("time", ""))
        current_phase = str(state.get("day_phase", ""))
        memory_phase = str(temporal.get("day_phase", ""))
        score = 0.0
        if current_time and memory_time and current_time != memory_time:
            score += 0.5
        if current_phase and memory_phase and current_phase != memory_phase:
            score += 0.5
        return score
