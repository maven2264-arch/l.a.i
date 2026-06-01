"""Recursive goal sharding for the LAI personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from LAI_PERSONAL_AGENT.task_planner import JsonTaskPlanner


@dataclass(slots=True)
class GoalSharder:
    """Breaks task-plan steps into smaller atomic tasks with dependencies."""

    planner: JsonTaskPlanner = field(default_factory=JsonTaskPlanner)

    def shard_goal(
        self,
        goal: str,
        phase: int,
        preferred_apps: list[str] | None = None,
    ) -> dict[str, Any]:
        """Build a plan and recursively shard each step into atomic tasks."""
        plan = self.planner.build_plan(goal=goal, phase=phase, preferred_apps=preferred_apps or [])
        atomic_tasks: list[dict[str, Any]] = []
        previous_step_task_id: str | None = None

        for step in plan["steps"]:
            sub_task_ids: list[str] = []
            sub_steps = step.get("sub_steps", [])
            for index, sub_step in enumerate(sub_steps, start=1):
                task_id = "task-{0}-{1}".format(step["step_number"], index)
                dependencies = []
                if index > 1:
                    dependencies.append("task-{0}-{1}".format(step["step_number"], index - 1))
                elif previous_step_task_id:
                    dependencies.append(previous_step_task_id)
                atomic_tasks.append(
                    {
                        "task_id": task_id,
                        "step_number": step["step_number"],
                        "category": step["category"],
                        "title": sub_step,
                        "depends_on": dependencies,
                        "verification_target": step["expected_result"],
                        "status": "pending",
                    }
                )
                sub_task_ids.append(task_id)
            if sub_task_ids:
                previous_step_task_id = sub_task_ids[-1]

        return {
            "goal": plan["goal"],
            "phase": plan["phase"],
            "agent_name": plan["agent_name"],
            "semantic_profile": plan["semantic_profile"],
            "preferred_apps": plan["preferred_apps"],
            "steps": plan["steps"],
            "atomic_tasks": atomic_tasks,
            "dependency_count": sum(len(task["depends_on"]) for task in atomic_tasks),
        }

    def execution_order(self, shard_plan: dict[str, Any]) -> list[str]:
        """Return the current task order implied by the shard output."""
        return [task["task_id"] for task in shard_plan.get("atomic_tasks", [])]
