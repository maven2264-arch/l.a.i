"""Master integration runtime for the LAI personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from LAI_PERSONAL_AGENT.goal_sharding import GoalSharder
from LAI_PERSONAL_AGENT.improvement_engine import PersonalImprovementEngine
from LAI_PERSONAL_AGENT.optimization_engine import OptimizationEngine
from LAI_PERSONAL_AGENT.task_queue_runtime import TaskQueueRuntime
from LAI_PERSONAL_AGENT.trusted_ingestion import TrustedIngestionManager


@dataclass(slots=True)
class IntegratedPersonalAgentRuntime:
    """Runs the end-to-end personal-agent pipeline across all built modules."""

    workspace_root: Path
    sharder: GoalSharder = field(default_factory=GoalSharder)
    queue_runtime: TaskQueueRuntime = field(init=False)
    ingestion: TrustedIngestionManager = field(init=False)
    improvement_engine: PersonalImprovementEngine = field(default_factory=PersonalImprovementEngine)
    optimization_engine: OptimizationEngine = field(default_factory=OptimizationEngine)

    def __post_init__(self) -> None:
        self.workspace_root.mkdir(parents=True, exist_ok=True)
        self.queue_runtime = TaskQueueRuntime(self.workspace_root)
        self.ingestion = TrustedIngestionManager(self.workspace_root)

    def run_goal_pipeline(
        self,
        goal: str,
        phase: int = 24,
        preferred_apps: list[str] | None = None,
        ingest_urls: list[str] | None = None,
        max_cycles: int = 20,
    ) -> dict[str, Any]:
        """Execute the integrated flow from goal to optimization output."""
        preferred_apps = preferred_apps or []
        ingest_urls = ingest_urls or []

        shard_plan = self.sharder.shard_goal(goal=goal, phase=phase, preferred_apps=preferred_apps)
        state = self.queue_runtime.enqueue_goal(shard_plan)
        queue_id = state["queued_goals"][-1]["queue_id"]

        cycle_count = 0
        while cycle_count < max_cycles:
            cycle_count += 1
            state = self.queue_runtime.run_background_cycle(max_tasks=10)
            queued_goal = next((item for item in state["queued_goals"] if item["queue_id"] == queue_id), None)
            if not queued_goal or queued_goal["status"] in {"completed", "failed"}:
                break

        ingestion_results = []
        for url in ingest_urls:
            try:
                ingestion_results.append(self.ingestion.fetch_text(url))
            except Exception as exc:  # noqa: BLE001
                ingestion_results.append({"url": url, "error": str(exc)})

        latest_report = self.queue_runtime.recorder.history.load_latest_report()
        memory_snapshot = self.queue_runtime.recorder.memory.snapshot()
        improvement_report = self.improvement_engine.analyze(latest_report, memory_snapshot)
        optimization_report = self.optimization_engine.build_plan(improvement_report, memory_snapshot)

        return {
            "goal": goal,
            "phase": phase,
            "queue_id": queue_id,
            "cycles_executed": cycle_count,
            "queue_state": self.queue_runtime.snapshot(),
            "latest_report": latest_report,
            "memory_snapshot": memory_snapshot,
            "improvement_report": improvement_report,
            "optimization_report": optimization_report,
            "ingestion_results": ingestion_results,
        }
