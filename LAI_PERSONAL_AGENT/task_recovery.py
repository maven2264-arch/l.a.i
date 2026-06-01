"""Task verification, retry, and fallback handling for the personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class TaskRecoveryEngine:
    """Evaluates outcomes and proposes retries or fallback actions."""

    max_retries: int = 2

    def evaluate(
        self,
        task: dict[str, Any],
        outcome: dict[str, Any],
    ) -> dict[str, Any]:
        """Evaluate whether a task met its verification target."""
        verification_target = str(task.get("verification_target", "")).lower()
        outcome_text = " ".join(
            str(value).lower()
            for key, value in outcome.items()
            if key in {"status", "message", "details", "result"}
        )
        success = outcome.get("status") in {"ok", "success", "completed"}
        evidence_score = 0.0
        if verification_target and outcome_text:
            target_tokens = set(verification_target.split())
            outcome_tokens = set(outcome_text.split())
            overlap = len(target_tokens & outcome_tokens)
            evidence_score = overlap / max(1, len(target_tokens))
        verified = success or evidence_score >= 0.22
        return {
            "task_id": task.get("task_id"),
            "verified": verified,
            "success": success,
            "evidence_score": round(evidence_score, 3),
            "reason": "verification target matched" if verified else "verification target not satisfied",
        }

    def next_action(
        self,
        task: dict[str, Any],
        evaluation: dict[str, Any],
        attempts: int,
    ) -> dict[str, Any]:
        """Decide whether to accept, retry, or fallback."""
        if evaluation["verified"]:
            return {
                "task_id": task.get("task_id"),
                "decision": "accept",
                "next_attempt": attempts,
                "fallback": None,
            }
        if attempts < self.max_retries:
            return {
                "task_id": task.get("task_id"),
                "decision": "retry",
                "next_attempt": attempts + 1,
                "fallback": None,
            }
        return {
            "task_id": task.get("task_id"),
            "decision": "fallback",
            "next_attempt": attempts,
            "fallback": self._fallback_task(task),
        }

    def _fallback_task(self, task: dict[str, Any]) -> dict[str, Any]:
        """Generate a fallback variant of a task."""
        title = task.get("title", "task")
        category = task.get("category", "general")
        return {
            "task_id": "{0}-fallback".format(task.get("task_id", "task")),
            "category": category,
            "title": "Fallback for {0}".format(title),
            "depends_on": [task.get("task_id")],
            "verification_target": task.get("verification_target", ""),
            "status": "pending",
            "strategy": "alternate_path",
        }
