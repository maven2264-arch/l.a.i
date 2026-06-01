"""Self-improvement analysis for the LAI personal-agent shell."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class PersonalImprovementEngine:
    """Analyzes recurring patterns in task history and run reports."""

    def analyze(
        self,
        latest_report: dict[str, Any],
        memory_snapshot: dict[str, Any],
    ) -> dict[str, Any]:
        """Produce structured improvement insights from reports and memory."""
        forever = memory_snapshot.get("forever", {})
        task_history = forever.get("task_history", [])
        long_term = memory_snapshot.get("long_term", {})
        learned_behaviors = long_term.get("learned_behaviors", [])
        event_statuses = Counter(event.get("status", "unknown") for event in latest_report.get("events", []))
        failed_steps = [entry for entry in task_history if entry.get("status") in {"failed", "error"}]
        completed_steps = [entry for entry in task_history if entry.get("status") in {"ok", "success", "completed"}]
        repeated_step_names = Counter(entry.get("step", "unknown") for entry in task_history if entry.get("step"))

        recommendations = []
        if failed_steps:
            most_failed = Counter(entry.get("step", "unknown") for entry in failed_steps).most_common(1)[0][0]
            recommendations.append("Create a stronger fallback path for step: {0}".format(most_failed))
        if event_statuses.get("ok", 0) + event_statuses.get("success", 0) >= 3:
            recommendations.append("Promote stable successful steps into reusable helpers.")
        if learned_behaviors:
            recommendations.append("Reuse learned behaviors before generating new execution paths.")
        repeated = [name for name, count in repeated_step_names.items() if count >= 2]
        if repeated:
            recommendations.append("Bundle repeated steps into a shared automation routine.")
        if not recommendations:
            recommendations.append("Current execution pattern is stable; continue collecting evidence.")

        return {
            "report_status": latest_report.get("status"),
            "failed_step_count": len(failed_steps),
            "completed_step_count": len(completed_steps),
            "repeated_steps": repeated,
            "recommendations": recommendations,
        }
