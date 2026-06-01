"""Appraisal model for more human-like emotional interpretation."""

from __future__ import annotations

from typing import Any


class AppraisalEngine:
    """Converts situations into appraisal dimensions used by emotion and choice."""

    def appraise(
        self,
        state: dict[str, Any],
        mission: dict[str, Any],
        emotions: dict[str, float],
        body_state: dict[str, Any],
        social_model: dict[str, Any],
    ) -> dict[str, float]:
        threat_level = float(state.get("threat_level", 0.0))
        novelty = max(
            float(state.get("novelty_score", 0.0)),
            min(1.0, (len(state.get("items", [])) * 0.12) + (len(state.get("locations", [])) * 0.04)),
        )
        mission_name = mission.get("name", "")
        goal_congruence = 0.45
        if mission_name in {"self_care", "rest_and_dream"}:
            goal_congruence += max(0.0, 0.25 - (body_state.get("strain", 0.0) * 0.2))
        if mission_name in {"social_contact", "build_community"} and social_model.get("social_opportunity", 0.0) > 0.5:
            goal_congruence += 0.2
        if mission_name == "survive_night":
            goal_congruence += max(0.0, 0.3 - (threat_level * 0.15))
        control = max(
            0.0,
            min(
                1.0,
                0.55
                + (float(emotions.get("confidence", 0.5)) - 0.5) * 0.7
                - (body_state.get("strain", 0.0) * 0.25)
                - (threat_level * 0.2),
            ),
        )
        certainty = max(
            0.0,
            min(1.0, 0.55 + (float(emotions.get("focus", 0.5)) - 0.5) * 0.6 - (novelty * 0.25)),
        )
        social_meaning = max(
            0.0,
            min(
                1.0,
                social_model.get("social_opportunity", 0.0) * 0.5
                + social_model.get("relationship_intensity", 0.0) * 0.35
                + social_model.get("norm_pressure", 0.0) * 0.15,
            ),
        )
        accountability = max(
            0.0,
            min(
                1.0,
                0.45
                + social_model.get("norm_pressure", 0.0) * 0.35
                + social_model.get("mind_readiness", 0.0) * 0.15,
            ),
        )
        loss_gain = max(
            -1.0,
            min(
                1.0,
                goal_congruence
                - threat_level * 0.45
                - body_state.get("pain", 0.0) * 0.25
                + social_model.get("support_signal", 0.0) * 0.15,
            ),
        )
        return {
            "novelty": round(novelty, 3),
            "goal_congruence": round(goal_congruence, 3),
            "control": round(control, 3),
            "certainty": round(certainty, 3),
            "social_meaning": round(social_meaning, 3),
            "accountability": round(accountability, 3),
            "loss_gain": round(loss_gain, 3),
        }
