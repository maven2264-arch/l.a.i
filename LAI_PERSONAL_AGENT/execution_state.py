"""Execution-state hooks that synchronize reporting and memory updates."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from LAI_PERSONAL_AGENT.logging_tools import RunHistoryManager
from LAI_PERSONAL_AGENT.memory_tools import PersonalMemoryManager


@dataclass(slots=True)
class ExecutionStateRecorder:
    """Coordinates step-level persistence across reports and memory tiers."""

    workspace_root: Path
    history: RunHistoryManager = field(init=False)
    memory: PersonalMemoryManager = field(init=False)

    def __post_init__(self) -> None:
        self.history = RunHistoryManager(self.workspace_root)
        self.memory = PersonalMemoryManager(self.workspace_root)

    def start_goal(self, goal: str, phase: int) -> dict[str, Any]:
        """Start a run and prime short-term memory with the active goal."""
        run = self.history.start_run(goal=goal, phase=phase)
        self.memory.update_short_term(session_goal=goal, event={"kind": "goal_started", "phase": phase})
        self.memory.update_forever(
            task_result={"goal": goal, "phase": phase, "status": "started"},
            decision={"phase": phase, "goal": goal, "reason": "execution began"},
        )
        return run

    def record_step(
        self,
        run: dict[str, Any],
        step: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
        knowledge: str | None = None,
        snippet: dict[str, Any] | None = None,
        behavior: str | None = None,
        improvement: str | None = None,
    ) -> dict[str, Any]:
        """Persist a completed step across event history and memory tiers."""
        details = details or {}
        event = self.history.append_event(run, step=step, status=status, message=message, details=details)
        self.memory.update_short_term(
            active_step=step,
            event={"step": step, "status": status, "message": message, "details": details},
        )
        self.memory.update_long_term(knowledge=knowledge, snippet=snippet, behavior=behavior)
        self.memory.update_forever(
            task_result={"goal": run["goal"], "phase": run["phase"], "step": step, "status": status},
            decision={"step": step, "message": message, "details": details},
            improvement=improvement,
        )
        return event

    def finalize_goal(
        self,
        run: dict[str, Any],
        status: str,
        improvements: list[str] | None = None,
    ) -> dict[str, Any]:
        """Finalize the run and persist outcome summary back into memory."""
        report = self.history.finalize_run(run, status=status, improvements=improvements)
        self.memory.update_short_term(event={"kind": "goal_finished", "status": status})
        self.memory.update_forever(
            task_result={
                "goal": run["goal"],
                "phase": run["phase"],
                "status": status,
                "event_count": report["event_count"],
            },
            decision={"phase": run["phase"], "summary": "run finalized", "status": status},
        )
        for improvement in improvements or []:
            self.memory.update_forever(improvement=improvement)
        return report
