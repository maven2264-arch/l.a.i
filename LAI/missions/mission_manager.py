"""Mission selection and tracking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from LAI.missions.mission_types import DEFAULT_MISSIONS, DEFAULT_NEEDS


@dataclass
class MissionManager:
    """Chooses and tracks the active mission."""

    missions: list[dict[str, Any]] = field(default_factory=lambda: list(DEFAULT_MISSIONS))
    active_mission: dict[str, Any] = field(default_factory=dict)
    needs: dict[str, float] = field(default_factory=lambda: dict(DEFAULT_NEEDS))
    mission_history: list[dict[str, Any]] = field(default_factory=list)
    active_chain: list[str] = field(default_factory=list)

    def get_current_mission(
        self,
        state: dict[str, Any],
        emotions: dict[str, float] | None = None,
        memory_stats: dict[str, int] | None = None,
        body_state: dict[str, float] | None = None,
        social_model: dict[str, Any] | None = None,
        subconscious_signals: dict[str, float] | None = None,
        self_model: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        emotions = emotions or {}
        memory_stats = memory_stats or {}
        body_state = body_state or {}
        social_model = social_model or {}
        subconscious_signals = subconscious_signals or {}
        self_model = self_model or {}
        self._update_needs(state, emotions, memory_stats, body_state, social_model)
        self.active_mission = self._choose_mission(
            state,
            emotions,
            body_state,
            social_model,
            subconscious_signals,
            self_model,
        )
        self.active_chain = self._build_chain(self.active_mission, state)
        self.active_mission["chain"] = list(self.active_chain)
        self.mission_history.append(self.active_mission)
        self.mission_history = self.mission_history[-10:]
        return self.active_mission

    def _update_needs(
        self,
        state: dict[str, Any],
        emotions: dict[str, float],
        memory_stats: dict[str, int],
        body_state: dict[str, float],
        social_model: dict[str, Any],
    ) -> None:
        if state.get("time") == "night":
            self.needs["safety"] = self._clamp(self.needs["safety"] + 0.15)
            self.needs["energy"] = self._clamp(self.needs["energy"] - 0.08)
        else:
            self.needs["curiosity"] = self._clamp(self.needs["curiosity"] + 0.06)
            self.needs["energy"] = self._clamp(self.needs["energy"] - 0.03)
        if state.get("entities"):
            self.needs["safety"] = self._clamp(self.needs["safety"] + 0.18)
            self.needs["health"] = self._clamp(self.needs["health"] - 0.08)
        if state.get("items") or state.get("blocks"):
            self.needs["ambition"] = self._clamp(self.needs["ambition"] + 0.05)
            self.needs["entertainment"] = self._clamp(self.needs["entertainment"] + 0.02)
        daily_needs = state.get("daily_needs", {})
        if daily_needs:
            if daily_needs.get("hunger", 0.0) > 0.6 or daily_needs.get("thirst", 0.0) > 0.6:
                self.needs["wellbeing"] = self._clamp(self.needs["wellbeing"] - 0.15)
            if daily_needs.get("social", 0.0) > 0.6:
                self.needs["social"] = self._clamp(self.needs["social"] + 0.04)
        if emotions.get("fatigue", 0.5) > 0.6:
            self.needs["energy"] = self._clamp(self.needs["energy"] - 0.12)
        if emotions.get("curiosity", 0.5) > 0.6:
            self.needs["curiosity"] = self._clamp(self.needs["curiosity"] + 0.08)
        if emotions.get("regret", 0.5) > 0.65:
            self.needs["safety"] = self._clamp(self.needs["safety"] + 0.08)
        if memory_stats.get("long_term", 0) > 3:
            self.needs["social"] = self._clamp(self.needs["social"] + 0.05)
            self.needs["autonomy"] = self._clamp(self.needs["autonomy"] + 0.04)
        if body_state:
            if body_state.get("strain", 0.0) > 0.6 or body_state.get("pain", 0.0) > 0.4:
                self.needs["wellbeing"] = self._clamp(self.needs["wellbeing"] - 0.12)
                self.needs["energy"] = self._clamp(self.needs["energy"] - 0.08)
            if body_state.get("social_need", 0.0) > 0.6:
                self.needs["social"] = self._clamp(self.needs["social"] + 0.05)
        if social_model.get("social_opportunity", 0.0) > 0.6:
            self.needs["social"] = self._clamp(self.needs["social"] + 0.05)
            self.needs["autonomy"] = self._clamp(self.needs["autonomy"] + 0.03)

    def _choose_mission(
        self,
        state: dict[str, Any],
        emotions: dict[str, float],
        body_state: dict[str, float],
        social_model: dict[str, Any],
        subconscious_signals: dict[str, float],
        self_model: dict[str, Any],
    ) -> dict[str, Any]:
        boredom = float(emotions.get("boredom", 0.5))
        loneliness = float(emotions.get("loneliness", 0.5))
        curiosity = float(emotions.get("curiosity", 0.5))
        iq_years = float(self_model.get("iq_years", 0.0))
        desires = set(self_model.get("desires", []))
        if subconscious_signals.get("novelty_seek", 0.0) > 0.5:
            return self._mission("creative_thinking", 7, "subconscious novelty pressure interrupts routine")
        if "research_deeper" in desires or iq_years >= 3.0:
            return self._mission("creative_thinking", 8, "mature iq-years increase research and deep learning goals")
        if "learn_more" in desires or "self_development" in desires or float(self_model.get("knowledge_thirst", 0.0)) > 0.68:
            return self._mission("self_development", 9, "intense learning urge calls for dedicated self-development")
        if "argue_better" in desires and social_model.get("social_opportunity", 0.0) > 0.5:
            return self._mission("social_contact", 7, "growth goal is better argument and clearer opinions")
        if "solve_problems" in desires and state.get("opportunities"):
            return self._mission("daily_life", 7, "growth goal is solving real problems in daily life")
        if self.needs["energy"] < 0.3:
            return self._mission("rest_and_dream", 10, "low energy and recovery need")
        if loneliness > 0.72 and social_model.get("social_opportunity", 0.0) > 0.45:
            return self._mission("social_contact", 8, "loneliness is high and connection is reachable")
        if boredom > 0.74 and curiosity > 0.52:
            return self._mission("creative_thinking", 7, "boredom is high and imagination wants novelty")
        if boredom > 0.78:
            return self._mission("seek_entertainment", 7, "boredom is high and stimulation is needed")
        if body_state.get("pain", 0.0) > 0.45 or body_state.get("strain", 0.0) > 0.7:
            return self._mission("self_care", 9, "body state indicates strain, pain, or depletion")
        if self.needs["safety"] > 0.72 or state.get("time") == "night":
            return self._mission("survive_night", 9, "nighttime danger or safety pressure")
        if self.needs["wellbeing"] < 0.5:
            return self._mission("self_care", 8, "body comfort and daily needs require attention")
        if state.get("activities") and any(
            activity in state.get("activities", []) for activity in ["work", "study", "eat", "visit_location"]
        ):
            return self._mission("daily_life", 6, "real-life routine options are available")
        if state.get("law_system") and state.get("citizens"):
            if state.get("legal_status", {}).get("wanted_level", 0.0) > 0.25:
                return self._mission("civic_life", 8, "legal pressure requires careful civic choices")
            if state.get("opportunities") and self.needs["autonomy"] > 0.68 and self.needs["ambition"] > 0.58:
                return self._mission("seek_advantage", 6, "autonomy and opportunity create temptation or leverage")
        if self.needs["entertainment"] > 0.68 and not state.get("entities"):
            return self._mission("seek_entertainment", 6, "desire for stimulation and novelty")
        if social_model.get("social_opportunity", 0.0) > 0.65 and self.needs["social"] > 0.58:
            return self._mission("social_contact", 7, "nearby minds make social contact meaningful")
        if self.needs["social"] > 0.62 and self.needs["autonomy"] > 0.6:
            return self._mission("social_contact", 6, "wants dialogue, opinion, and response")
        if state.get("people") and state.get("structures"):
            return self._mission("build_community", 6, "others are nearby and shared life can improve")
        if emotions.get("curiosity", 0.5) > 0.68 and self.needs["curiosity"] > 0.65:
            return self._mission("explore_area", 7, "strong curiosity and discovery drive")
        if self.needs["social"] > 0.62 or emotions.get("anger", 0.5) > 0.62:
            return self._mission("express_internal_state", 6, "internal pressure to speak or express")
        if self.needs["ambition"] > 0.62 and state.get("blocks"):
            return self._mission("collect_resources", 7, "materials available for progress")
        if emotions.get("focus", 0.5) > 0.64 and emotions.get("calm", 0.5) > 0.55:
            return self._mission("creative_thinking", 6, "stable focus suitable for new ideas")
        return self._mission("explore_area", 5, "default autonomous exploration")

    def _mission(self, name: str, priority: int, reason: str) -> dict[str, Any]:
        template = next((mission for mission in self.missions if mission["name"] == name), {"name": name})
        return {
            "name": name,
            "type": template.get("category", name),
            "priority": priority,
            "category": template.get("category", "general"),
            "description": template.get("description", ""),
            "reason": reason,
            "needs": dict(self.needs),
        }

    def _build_chain(self, mission: dict[str, Any], state: dict[str, Any]) -> list[str]:
        name = mission.get("name")
        if name == "collect_resources":
            return ["collect wood", "craft tool", "mine stone"]
        if name == "survive_night":
            return ["scan threats", "seek shelter", "recover"]
        if name == "creative_thinking":
            return ["observe patterns", "generate idea", "test plan"]
        if name == "seek_entertainment":
            return ["look for novelty", "imagine alternatives", "choose what feels interesting"]
        if name == "social_contact":
            return ["ask question", "state opinion", "accept or reject response"]
        if name == "build_community":
            return ["find person", "help or trade", "improve structure"]
        if name == "daily_life":
            return ["check needs", "choose place or task", "complete routine"]
        if name == "self_care":
            return ["notice body state", "eat or drink", "recover comfort"]
        if name == "civic_life":
            return ["check legal risk", "choose compliance or avoidance", "protect reputation"]
        if name == "seek_advantage":
            return ["scan opportunity", "judge risk and secrecy", "take or reject advantage"]
        if name == "explore_area" and state.get("blocks"):
            return ["survey nearby resources", "move to target", "record discovery"]
        if name == "self_development":
            return ["review progress", "learn intentionally", "apply the insight"]
        return [name] if name else []

    def update_after_result(self, result: dict[str, Any]) -> None:
        status = result.get("status")
        reward = float(result.get("reward", 0))
        if status == "success":
            self.needs["ambition"] = self._clamp(self.needs["ambition"] + 0.04)
            self.needs["social"] = self._clamp(self.needs["social"] + 0.02)
            if self.active_mission.get("name") == "self_care":
                self.needs["wellbeing"] = self._clamp(self.needs["wellbeing"] + 0.12)
                self.needs["energy"] = self._clamp(self.needs["energy"] + 0.07)
            if self.active_mission.get("name") == "daily_life":
                self.needs["entertainment"] = self._clamp(self.needs["entertainment"] - 0.06)
                self.needs["curiosity"] = self._clamp(self.needs["curiosity"] + 0.04)
        if reward < 0:
            self.needs["safety"] = self._clamp(self.needs["safety"] + 0.06)
            self.needs["health"] = self._clamp(self.needs["health"] - 0.05)
        if self.active_mission.get("name") == "rest_and_dream" and status == "success":
            self.needs["energy"] = self._clamp(self.needs["energy"] + 0.35)

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, round(value, 3)))
