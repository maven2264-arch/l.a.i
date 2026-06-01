"""Reward heuristics."""

from __future__ import annotations

from typing import Any


class RewardSystem:
    """Assigns scalar rewards from action results."""

    def compute(
        self,
        state: dict[str, Any],
        action: dict[str, Any],
        result: dict[str, Any],
    ) -> int:
        reward = 0
        action_type = action.get("type")
        mission = action.get("mission", "")
        mission_alignment = {
            "self_care": {"eat", "drink", "exercise", "sleep"},
            "daily_life": {"work", "study", "visit_location", "socialize"},
            "creative_thinking": {"generate_idea", "imagine", "ask_self"},
            "social_contact": {"ask_others", "state_opinion", "socialize", "help_person"},
            "build_community": {"help_person", "trade", "build_structure"},
            "survive_night": {"seek_shelter", "retreat", "observe"},
            "collect_resources": {"collect_resource", "craft_plan"},
        }
        if state.get("entities") and action.get("type") == "retreat":
            reward += 3
        if state.get("blocks") and action.get("type") == "collect_resource":
            reward += 4
        if action.get("type") in {"generate_idea", "dream"}:
            reward += 2
        if action.get("type") == "speak" and result.get("speech"):
            reward += 1
        money_delta = float(result.get("money_delta", 0.0))
        credits = float(state.get("inventory", {}).get("credits", 0.0))
        if money_delta > 0:
            reward += max(1, int(round(money_delta / 4.0)))
        elif money_delta < 0:
            reward -= max(0, int(round(abs(money_delta) / 6.0)))
        if credits < 8 and action_type in {"work", "trade", "study"}:
            reward += 2
        if credits < 5 and action_type in {"eat", "drink", "play"}:
            reward -= 2
        if mission in mission_alignment:
            if action_type in mission_alignment[mission]:
                reward += 3
            else:
                reward -= 2
        if result.get("status") == "failed":
            reward -= 5
        if result.get("status") == "success":
            reward += 2
        return reward
