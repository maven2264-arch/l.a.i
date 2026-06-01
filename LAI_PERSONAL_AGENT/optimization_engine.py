"""Optimization suggestion and refactor targeting for the personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class OptimizationEngine:
    """Transforms improvement findings into concrete optimization proposals."""

    def build_plan(
        self,
        improvement_report: dict[str, Any],
        memory_snapshot: dict[str, Any],
    ) -> dict[str, Any]:
        """Return ranked optimization proposals and refactor targets."""
        recommendations = improvement_report.get("recommendations", [])
        repeated_steps = improvement_report.get("repeated_steps", [])
        long_term = memory_snapshot.get("long_term", {})
        reusable_snippets = long_term.get("reusable_snippets", [])

        proposals = []
        for recommendation in recommendations:
            proposals.append(self._proposal_from_recommendation(recommendation, repeated_steps))

        if reusable_snippets:
            proposals.append(
                {
                    "title": "Promote reusable snippets into shared helper modules",
                    "target_area": "helper_library",
                    "expected_impact": "reduce duplicated script and scaffold logic",
                    "priority": "medium",
                }
            )

        refactor_targets = []
        if repeated_steps:
            refactor_targets.append(
                {
                    "target_type": "repeated_steps",
                    "items": repeated_steps,
                    "suggested_action": "extract shared helper or macro routine",
                }
            )
        if reusable_snippets:
            refactor_targets.append(
                {
                    "target_type": "reusable_snippets",
                    "items": [snippet.get("name", "snippet") for snippet in reusable_snippets if snippet.get("name")],
                    "suggested_action": "move into shared helper module",
                }
            )

        priorities = {"high": 0, "medium": 1, "low": 2}
        proposals.sort(key=lambda item: priorities.get(item["priority"], 3))
        return {
            "proposal_count": len(proposals),
            "proposals": proposals,
            "refactor_targets": refactor_targets,
        }

    def _proposal_from_recommendation(
        self,
        recommendation: str,
        repeated_steps: list[str],
    ) -> dict[str, Any]:
        lowered = recommendation.lower()
        if "fallback" in lowered:
            return {
                "title": recommendation,
                "target_area": "task_recovery",
                "expected_impact": "improve resilience for unstable execution paths",
                "priority": "high",
            }
        if "reusable helpers" in lowered or "shared automation routine" in lowered:
            return {
                "title": recommendation,
                "target_area": "helper_library",
                "expected_impact": "reduce repeated work across similar tasks",
                "priority": "high" if repeated_steps else "medium",
            }
        if "learned behaviors" in lowered:
            return {
                "title": recommendation,
                "target_area": "memory_and_execution",
                "expected_impact": "reuse prior successful decisions before creating new flows",
                "priority": "medium",
            }
        return {
            "title": recommendation,
            "target_area": "general_execution",
            "expected_impact": "improve consistency and maintainability",
            "priority": "medium",
        }
