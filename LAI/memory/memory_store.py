"""Composite memory storage and persistence."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from LAI.config.settings import Settings
from LAI.memory.associative_memory import AssociativeMemory
from LAI.memory.long_term_memory import LongTermMemory
from LAI.memory.short_term_memory import ShortTermMemory


@dataclass
class MemoryStore:
    """Coordinates short-term, long-term, and associative memory."""

    settings: Settings
    short_term: ShortTermMemory = field(init=False)
    long_term: LongTermMemory = field(default_factory=LongTermMemory)
    associative: AssociativeMemory = field(default_factory=AssociativeMemory)
    MAX_SAFE_MEMORY_FILE_BYTES: int = 5 * 1024 * 1024

    def __post_init__(self) -> None:
        self.short_term = ShortTermMemory(capacity=self.settings.max_short_term_memories)
        self.long_term = LongTermMemory(capacity=self.settings.max_long_term_memories)

    def store_event(self, event: dict[str, Any]) -> None:
        event = self._prepare_event(event)
        overflowed = self.short_term.is_full()
        self.short_term.add(event)
        if overflowed or self._is_significant(event):
            self.long_term.add(event)

    def _is_significant(self, event: dict[str, Any]) -> bool:
        return event.get("salience", 0.0) >= 0.6

    def _prepare_event(self, event: dict[str, Any]) -> dict[str, Any]:
        enriched = dict(event)
        enriched["state"] = self._compact_state(enriched.get("state", {}))
        enriched["result"] = self._compact_result(enriched.get("result", {}))
        enriched["episode_id"] = "episode-{0}".format(enriched.get("time", len(self.short_term.snapshot())))
        enriched["temporal_context"] = self._temporal_context(enriched.get("state", {}))
        enriched["autobiographical_summary"] = self._autobiographical_summary(enriched)
        enriched["salience"] = self._calculate_salience(enriched)
        existing_memories = self.short_term.snapshot() + self.long_term.snapshot()
        enriched["associations"] = self.associative.build_links(enriched, existing_memories)
        return enriched

    @staticmethod
    def _compact_state(state: dict[str, Any]) -> dict[str, Any]:
        compact = dict(state)
        for key in (
            "districts",
            "buildings",
            "housing",
            "workplaces",
            "entertainment_places",
            "citizens",
            "properties",
            "locations",
            "people",
            "nearby_people",
            "nearby_buildings",
            "opportunities",
        ):
            value = compact.get(key)
            if isinstance(value, list):
                compact[key] = value[:6]
        city = compact.get("city", {})
        if isinstance(city, dict):
            compact["city"] = {
                "name": city.get("name"),
                "scale": city.get("scale"),
                "district_count": len(city.get("districts", [])),
                "building_count": len(city.get("buildings", [])),
            }
        world_model = compact.get("world_model", {})
        if isinstance(world_model, dict):
            compact["world_model"] = dict(world_model)
        frame = compact.get("frame")
        if isinstance(frame, dict):
            compact["frame"] = {
                "width": frame.get("width"),
                "height": frame.get("height"),
                "timestamp": frame.get("timestamp"),
                "source": frame.get("source"),
            }
        vision = compact.get("vision")
        if isinstance(vision, dict):
            compact["vision"] = {
                "clarity": vision.get("clarity"),
                "source": vision.get("source"),
                "threat_summary": vision.get("threat_summary", {}),
                "objects": list(vision.get("objects", []))[:6],
                "hazards": list(vision.get("hazards", []))[:6],
            }
        return compact

    @staticmethod
    def _compact_result(result: dict[str, Any]) -> dict[str, Any]:
        compact = dict(result)
        world_state = compact.get("world_state")
        if isinstance(world_state, dict):
            compact["world_state"] = {
                "status": world_state.get("status"),
                "current_zone": world_state.get("current_zone"),
                "inventory": dict(world_state.get("inventory", {})),
                "legal_status": dict(world_state.get("legal_status", {})),
                "reputation_field": dict(world_state.get("reputation_field", {})),
            }
        commands = compact.get("commands")
        if isinstance(commands, list):
            compact["commands"] = commands[:6]
        return compact

    @staticmethod
    def _temporal_context(state: dict[str, Any]) -> dict[str, Any]:
        return {
            "time": state.get("time"),
            "day_phase": state.get("day_phase"),
            "weather": (state.get("weather") or {}).get("condition")
            if isinstance(state.get("weather"), dict)
            else state.get("weather"),
        }

    def _autobiographical_summary(self, event: dict[str, Any]) -> str:
        mission = event.get("mission", {}).get("name", "continue").replace("_", " ")
        action = event.get("action", {}).get("type", "act").replace("_", " ")
        reward = float(event.get("result", {}).get("reward", 0.0))
        emotion_context = event.get("emotional_context", {})
        dominant = emotion_context.get("dominant_state", "neutral")
        people = event.get("state", {}).get("people", [])
        if people:
            social_anchor = " near {0}".format(people[0].get("name", people[0].get("type", "someone")))
        else:
            social_anchor = ""
        return "I tried to {0} by choosing to {1}{2} and it felt {3} with reward {4}.".format(
            mission,
            action,
            social_anchor,
            dominant,
            round(reward, 2),
        )

    def _calculate_salience(self, event: dict[str, Any]) -> float:
        result = event.get("result", {})
        reward = abs(float(result.get("reward", 0)))
        emotions = event.get("emotion", {})
        emotion_peak = max((abs(float(value) - 0.5) for value in emotions.values()), default=0.0)
        entity_pressure = min(len(event.get("state", {}).get("entities", [])) * 0.15, 0.3)
        reward_component = min(reward / 10.0, 0.5)
        return round(min(1.0, 0.2 + reward_component + emotion_peak + entity_pressure), 3)

    def recall_similar(
        self,
        state: dict[str, Any],
        current_emotions: dict[str, float] | None = None,
    ) -> list[dict[str, Any]]:
        memories = self.short_term.snapshot() + self.long_term.snapshot()
        return self.associative.find_related(state, memories, current_emotions=current_emotions)

    def ranked_recall(
        self,
        state: dict[str, Any],
        limit: int = 5,
        current_emotions: dict[str, float] | None = None,
    ) -> list[dict[str, Any]]:
        memories = self.short_term.snapshot() + self.long_term.snapshot()
        return self.associative.find_related(
            state,
            memories,
            limit=limit,
            current_emotions=current_emotions,
        )

    def recognize_patterns(
        self,
        state: dict[str, Any],
        current_emotions: dict[str, float] | None = None,
        limit: int = 5,
    ) -> dict[str, Any]:
        related = self.ranked_recall(state, limit=limit, current_emotions=current_emotions)
        action_counts: dict[str, int] = {}
        feeling_counts: dict[str, int] = {}
        time_matches = 0
        for memory in related:
            action = str(memory.get("action", {}).get("type", ""))
            if action:
                action_counts[action] = action_counts.get(action, 0) + 1
            top_feelings = (memory.get("emotional_context") or {}).get("top_feelings", [])
            for feeling in top_feelings[:2]:
                name = str(feeling)
                feeling_counts[name] = feeling_counts.get(name, 0) + 1
            temporal = memory.get("temporal_context", {})
            if temporal.get("time") == state.get("time") or temporal.get("day_phase") == state.get("day_phase"):
                time_matches += 1
        dominant_action = max(action_counts, key=action_counts.get) if action_counts else None
        dominant_feeling = max(feeling_counts, key=feeling_counts.get) if feeling_counts else None
        boredom_signal = self._recent_repetition_signal()
        return {
            "related_memories": related,
            "recognized_dominant_action": dominant_action,
            "recognized_dominant_feeling": dominant_feeling,
            "time_context_matches": time_matches,
            "boredom_signal": boredom_signal,
        }

    def _recent_repetition_signal(self) -> float:
        recent = self.short_term.snapshot()[-8:]
        if len(recent) < 3:
            return 0.0
        actions = [str(memory.get("action", {}).get("type", "")) for memory in recent if memory.get("action")]
        if not actions:
            return 0.0
        most_common = max(actions, key=actions.count)
        ratio = actions.count(most_common) / len(actions)
        return round(max(0.0, min(1.0, ratio)), 3)

    def save(self) -> None:
        self.settings.data_dir.mkdir(parents=True, exist_ok=True)
        payload = self._persistable_payload()
        text = json.dumps(payload, separators=(",", ":"))
        for attempt in range(4):
            suffix = ".json.{0}.{1}.tmp".format(os.getpid(), attempt)
            temp_file = self.settings.memory_file.with_suffix(suffix)
            try:
                temp_file.write_text(text, encoding="utf-8")
                temp_file.replace(self.settings.memory_file)
                return
            except PermissionError:
                time.sleep(0.05 * (attempt + 1))
                continue
            finally:
                if temp_file.exists():
                    try:
                        temp_file.unlink()
                    except OSError:
                        pass

    def load(self) -> None:
        if not self.settings.memory_file.exists():
            return
        if self._memory_file_oversized(self.settings.memory_file):
            self._quarantine_memory_file(self.settings.memory_file, reason="oversized")
            return
        try:
            payload = json.loads(self.settings.memory_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, MemoryError, OSError):
            self._quarantine_memory_file(self.settings.memory_file, reason="unreadable")
            return
        self.short_term = ShortTermMemory(capacity=self.settings.max_short_term_memories)
        for event in payload.get("short_term", []):
            self.short_term.add(self._normalize_loaded_event(event))
        self.long_term = LongTermMemory(
            capacity=self.settings.max_long_term_memories,
            entries=[
                self._normalize_loaded_event(event)
                for event in payload.get("long_term", [])[-min(self.settings.max_long_term_memories, 40) :]
            ],
        )

    def stats(self) -> dict[str, int]:
        return {
            "short_term": len(self.short_term.snapshot()),
            "long_term": len(self.long_term.snapshot()),
        }

    def feedback_summary(self) -> dict[str, int]:
        memories = self.short_term.snapshot()[-5:]
        repeated_failures = sum(1 for memory in memories if memory.get("result", {}).get("reward", 0) < 0)
        repeated_successes = sum(1 for memory in memories if memory.get("result", {}).get("reward", 0) > 0)
        return {
            "repeated_failures": repeated_failures,
            "repeated_successes": repeated_successes,
        }

    def recent_memories(self, limit: int = 10) -> list[dict[str, Any]]:
        memories = self.short_term.snapshot() + self.long_term.snapshot()
        return memories[-limit:]

    def autobiographical_recall(self, limit: int = 5) -> list[str]:
        memories = self.recent_memories(limit=limit)
        return [memory.get("autobiographical_summary", "") for memory in memories if memory.get("autobiographical_summary")]

    def life_narrative(self, limit: int = 8) -> str:
        summaries = self.autobiographical_recall(limit=limit)
        if not summaries:
            return "I do not yet have enough lived experience to form a life narrative."
        return " ".join(summaries)

    def _persistable_payload(self) -> dict[str, Any]:
        short_term = self.short_term.snapshot()[-min(self.settings.max_short_term_memories, 2) :]
        long_term_cap = min(self.settings.max_long_term_memories, 6)
        long_term = self.long_term.snapshot()[-long_term_cap:]
        return {
            "short_term": short_term,
            "long_term": long_term,
        }

    def _normalize_loaded_event(self, event: dict[str, Any]) -> dict[str, Any]:
        normalized = dict(event)
        normalized["state"] = self._compact_state(normalized.get("state", {}))
        normalized["result"] = self._compact_result(normalized.get("result", {}))
        associations = normalized.get("associations")
        if isinstance(associations, list):
            normalized["associations"] = associations[:4]
        emotional_context = normalized.get("emotional_context")
        if isinstance(emotional_context, dict):
            normalized["emotional_context"] = {
                "dominant_state": emotional_context.get("dominant_state"),
                "top_feelings": list(emotional_context.get("top_feelings", []))[:4],
                "emotional_pressure": emotional_context.get("emotional_pressure"),
            }
        return normalized

    def _memory_file_oversized(self, path: Path) -> bool:
        try:
            return path.stat().st_size > self.MAX_SAFE_MEMORY_FILE_BYTES
        except OSError:
            return False

    def _quarantine_memory_file(self, path: Path, reason: str) -> None:
        try:
            backup = path.with_name("{0}.{1}.bak".format(path.name, reason))
            if backup.exists():
                backup.unlink()
            path.replace(backup)
        except OSError:
            pass
