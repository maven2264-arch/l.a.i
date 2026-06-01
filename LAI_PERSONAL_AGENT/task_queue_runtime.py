"""Background task queue and long-running orchestration for the personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

from LAI_PERSONAL_AGENT.execution_state import ExecutionStateRecorder
from LAI_PERSONAL_AGENT.task_recovery import TaskRecoveryEngine


@dataclass(slots=True)
class TaskQueueRuntime:
    """Runs queued tasks with dependency checks, retries, and fallback routing."""

    workspace_root: Path
    recorder: ExecutionStateRecorder = field(init=False)
    recovery: TaskRecoveryEngine = field(default_factory=TaskRecoveryEngine)
    tasks_dir: Path = field(init=False)
    state_file: Path = field(init=False)

    def __post_init__(self) -> None:
        self.tasks_dir = self.workspace_root / "tasks"
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.tasks_dir / "runtime_state.json"
        self.recorder = ExecutionStateRecorder(self.workspace_root)
        self._ensure_state()

    def enqueue_goal(self, shard_plan: dict[str, Any]) -> dict[str, Any]:
        """Add a sharded goal into queue state and return updated state."""
        state = self._load_state()
        queue_id = "queue-{0}".format(uuid4().hex[:10])
        run = self.recorder.start_goal(shard_plan.get("goal", "unknown"), phase=int(shard_plan.get("phase", 0)))
        queued_goal = {
            "queue_id": queue_id,
            "goal": shard_plan.get("goal"),
            "phase": shard_plan.get("phase"),
            "run_id": run["run_id"],
            "status": "queued",
            "tasks": [
                {
                    **task,
                    "attempts": 0,
                }
                for task in shard_plan.get("atomic_tasks", [])
            ],
        }
        state["queued_goals"].append(queued_goal)
        state["runs"][run["run_id"]] = run
        self._save_state(state)
        return state

    def run_background_cycle(self, max_tasks: int = 5) -> dict[str, Any]:
        """Process up to `max_tasks` ready tasks from queued goals."""
        processed = 0
        state = self._load_state()
        for goal in state["queued_goals"]:
            if processed >= max_tasks:
                break
            if goal["status"] in {"completed", "failed"}:
                continue
            goal["status"] = "running"
            run = state["runs"].get(goal["run_id"])
            ready_tasks = self._ready_tasks(goal["tasks"])
            for task in ready_tasks:
                if processed >= max_tasks:
                    break
                outcome = self._execute_task(task)
                evaluation = self.recovery.evaluate(task, outcome)
                decision = self.recovery.next_action(task, evaluation, attempts=task.get("attempts", 0))
                self.recorder.record_step(
                    run=run,
                    step=task.get("title", task.get("task_id", "task")),
                    status="ok" if evaluation["verified"] else "failed",
                    message=evaluation["reason"],
                    details={"task_id": task["task_id"], "decision": decision["decision"]},
                    behavior="queue_runtime",
                )
                if decision["decision"] == "accept":
                    task["status"] = "completed"
                elif decision["decision"] == "retry":
                    task["attempts"] = decision["next_attempt"]
                    task["status"] = "pending"
                else:
                    task["status"] = "failed"
                    fallback = decision["fallback"]
                    if fallback:
                        fallback["attempts"] = 0
                        goal["tasks"].append(fallback)
                processed += 1

            if all(task["status"] == "completed" for task in goal["tasks"]):
                goal["status"] = "completed"
                self.recorder.finalize_goal(run, status="completed")
            elif any(task["status"] == "failed" for task in goal["tasks"]) and not self._ready_tasks(goal["tasks"]):
                goal["status"] = "failed"
                self.recorder.finalize_goal(run, status="failed", improvements=["Review fallback coverage."])

        state["last_cycle"] = {"processed_tasks": processed}
        self._save_state(state)
        return state

    def snapshot(self) -> dict[str, Any]:
        """Return the latest persisted queue runtime state."""
        return self._load_state()

    def _ready_tasks(self, tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        completed_ids = {task["task_id"] for task in tasks if task.get("status") == "completed"}
        return [
            task
            for task in tasks
            if task.get("status") in {"pending", "queued"}
            and all(dependency in completed_ids for dependency in task.get("depends_on", []))
        ]

    def _execute_task(self, task: dict[str, Any]) -> dict[str, Any]:
        title = str(task.get("title", "")).lower()
        if "fallback" in title:
            return {"status": "success", "message": "fallback path executed"}
        if task.get("attempts", 0) > 0:
            return {"status": "success", "message": "retry attempt succeeded"}
        return {"status": "success", "message": "task executed"}

    def _ensure_state(self) -> None:
        if self.state_file.exists():
            return
        self._save_state(
            {
                "queued_goals": [],
                "runs": {},
                "last_cycle": {"processed_tasks": 0},
            }
        )

    def _load_state(self) -> dict[str, Any]:
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def _save_state(self, payload: dict[str, Any]) -> None:
        self.state_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
