"""Subconscious-style impulse generator to break rigid loops."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class SubconsciousController:
    """Produces low-level impulses from habits, strain, and social context."""

    def infer(
        self,
        recent_actions: list[str],
        body_state: dict[str, Any],
        social_model: dict[str, Any],
    ) -> dict[str, float]:
        impulses = {
            "novelty_seek": 0.0,
            "social_seek": 0.0,
            "rest_seek": 0.0,
            "caution": 0.0,
        }
        if len(recent_actions) >= 5:
            dominant = max(set(recent_actions[-5:]), key=recent_actions[-5:].count)
            repeats = recent_actions[-5:].count(dominant)
            impulses["novelty_seek"] = max(0.0, (repeats - 2) * 0.2)
        strain = float(body_state.get("strain", 0.0))
        pain = float(body_state.get("pain", 0.0))
        impulses["rest_seek"] = min(1.0, strain * 0.6 + pain * 0.7)
        impulses["social_seek"] = min(1.0, float(social_model.get("social_opportunity", 0.0)) * 0.8)
        impulses["caution"] = min(1.0, float(social_model.get("norm_pressure", 0.0)) * 0.6 + pain * 0.2)
        return impulses
