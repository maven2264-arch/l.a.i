"""Body-state model for needs, strain, and felt physical condition."""

from __future__ import annotations

from typing import Any


class BodyModel:
    """Tracks a simplified embodied condition from world state and outcomes."""

    def __init__(self) -> None:
        self.state = {
            "pain": 0.1,
            "hunger": 0.4,
            "thirst": 0.4,
            "rest": 0.7,
            "comfort": 0.6,
            "safety": 0.6,
            "social_need": 0.5,
            "strain": 0.2,
        }

    def update_from_state(
        self,
        state: dict[str, Any],
        last_result: dict[str, Any] | None = None,
    ) -> dict[str, float]:
        daily_needs = state.get("daily_needs", {})
        if daily_needs:
            self.state["hunger"] = float(daily_needs.get("hunger", self.state["hunger"]))
            self.state["thirst"] = float(daily_needs.get("thirst", self.state["thirst"]))
            self.state["comfort"] = float(daily_needs.get("comfort", self.state["comfort"]))
            self.state["social_need"] = float(daily_needs.get("social", self.state["social_need"]))
        threat = float(state.get("threat_level", 0.0))
        face_pose_summary = state.get("face_pose_summary", {})
        comfort_signal = float(face_pose_summary.get("average_comfort_signal", 0.5))
        social_readability = float(face_pose_summary.get("average_social_readability", 0.0))
        body_language_tension = float(face_pose_summary.get("body_language_tension", 0.0))

        if face_pose_summary:
            self.state["comfort"] = round(
                max(0.0, min(1.0, (self.state["comfort"] * 0.7) + (comfort_signal * 0.3))),
                3,
            )
            self.state["social_need"] = round(
                max(0.0, min(1.0, self.state["social_need"] + 0.08 - (social_readability * 0.12))),
                3,
            )

        self.state["safety"] = round(max(0.0, min(1.0, 1.0 - threat)), 3)
        self.state["strain"] = round(
            max(
                0.0,
                min(
                    1.0,
                    (
                        self.state["hunger"]
                        + self.state["thirst"]
                        + (1.0 - self.state["comfort"])
                        + threat
                        + body_language_tension
                    )
                    / 5,
                ),
            ),
            3,
        )
        if state.get("status") == "idle":
            self.state["rest"] = round(min(1.0, self.state["rest"] + 0.03), 3)
        if last_result and float(last_result.get("reward", 0.0)) < 0:
            self.state["pain"] = round(min(1.0, self.state["pain"] + 0.05), 3)
        return dict(self.state)

    def integrate_result(self, action: dict[str, Any], result: dict[str, Any]) -> dict[str, float]:
        action_type = action.get("type")
        if action_type == "eat":
            self.state["hunger"] = round(max(0.0, self.state["hunger"] - 0.25), 3)
        elif action_type == "drink":
            self.state["thirst"] = round(max(0.0, self.state["thirst"] - 0.25), 3)
        elif action_type in {"sleep", "dream"}:
            self.state["rest"] = round(min(1.0, self.state["rest"] + 0.25), 3)
            self.state["strain"] = round(max(0.0, self.state["strain"] - 0.15), 3)
        elif action_type in {"exercise", "work"}:
            self.state["strain"] = round(min(1.0, self.state["strain"] + 0.06), 3)
        elif action_type in {"socialize", "help_person", "play", "ask_others"}:
            self.state["social_need"] = round(max(0.0, self.state["social_need"] - 0.1), 3)
        if float(result.get("reward", 0.0)) > 0:
            self.state["pain"] = round(max(0.0, self.state["pain"] - 0.03), 3)
        elif float(result.get("reward", 0.0)) < 0:
            self.state["pain"] = round(min(1.0, self.state["pain"] + 0.04), 3)
        return dict(self.state)
