"""Structured run history and reporting for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4


def utc_timestamp() -> str:
    """Return a stable UTC timestamp string."""
    return datetime.now(UTC).isoformat()


@dataclass(slots=True)
class RunEvent:
    """Structured event emitted during a personal-agent run."""

    run_id: str
    step: str
    status: str
    message: str
    source: str = "lai.personal_agent"
    created_at: str = field(default_factory=utc_timestamp)
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "step": self.step,
            "status": self.status,
            "message": self.message,
            "source": self.source,
            "created_at": self.created_at,
            "details": dict(self.details),
        }


class RunHistoryManager:
    """Writes JSONL event history and per-run summaries."""

    def __init__(self, workspace_root: Path) -> None:
        self.workspace_root = workspace_root
        self.logs_dir = workspace_root / "logs"
        self.reports_dir = workspace_root / "reports"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.logs_dir / "run_history.jsonl"
        self.latest_report_file = self.reports_dir / "latest_report.json"

    def start_run(self, goal: str, phase: int) -> dict[str, Any]:
        """Create a new run context for later event tracking."""
        run = {
            "run_id": "run-{0}".format(uuid4()),
            "goal": goal,
            "phase": phase,
            "started_at": utc_timestamp(),
            "events": [],
            "status": "running",
        }
        return run

    def append_event(
        self,
        run: dict[str, Any],
        step: str,
        status: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Append an event to the in-memory run and persist it to JSONL."""
        event = RunEvent(
            run_id=run["run_id"],
            step=step,
            status=status,
            message=message,
            details=details or {},
        )
        run["events"].append(event.to_dict())
        with self.history_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event.to_dict()) + "\n")
        return event.to_dict()

    def finalize_run(
        self,
        run: dict[str, Any],
        status: str,
        improvements: list[str] | None = None,
    ) -> dict[str, Any]:
        """Persist a final summary report for the completed run."""
        finished_at = utc_timestamp()
        report = {
            "run_id": run["run_id"],
            "goal": run["goal"],
            "phase": run["phase"],
            "started_at": run["started_at"],
            "finished_at": finished_at,
            "status": status,
            "event_count": len(run["events"]),
            "events": list(run["events"]),
            "improvements": list(improvements or []),
        }
        self.latest_report_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return report

    def load_latest_report(self) -> dict[str, Any]:
        """Return the latest report if it exists, otherwise an empty structure."""
        if not self.latest_report_file.exists():
            return {}
        return json.loads(self.latest_report_file.read_text(encoding="utf-8"))
