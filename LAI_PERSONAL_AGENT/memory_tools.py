"""Three-tier memory helpers for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def now_utc() -> str:
    """Return a UTC timestamp string for memory updates."""
    return datetime.now(UTC).isoformat()


def _read_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return dict(default)
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


@dataclass(slots=True)
class PersonalMemoryManager:
    """Maintains short, long, and forever memory files for later phases."""

    workspace_root: Path
    memory_dir: Path = field(init=False)
    short_path: Path = field(init=False)
    long_path: Path = field(init=False)
    forever_path: Path = field(init=False)

    def __post_init__(self) -> None:
        self.memory_dir = self.workspace_root / "memory"
        self.short_path = self.memory_dir / "memory_short.json"
        self.long_path = self.memory_dir / "memory_long.json"
        self.forever_path = self.memory_dir / "memory_forever.json"
        self.ensure_files()

    def ensure_files(self) -> None:
        """Create memory files with stable default structure."""
        _write_json(
            self.short_path,
            _read_json(
                self.short_path,
                {
                    "session_goal": None,
                    "active_steps": [],
                    "recent_events": [],
                    "updated_at": now_utc(),
                },
            ),
        )
        _write_json(
            self.long_path,
            _read_json(
                self.long_path,
                {
                    "project_knowledge": [],
                    "reusable_snippets": [],
                    "learned_behaviors": [],
                    "updated_at": now_utc(),
                },
            ),
        )
        _write_json(
            self.forever_path,
            _read_json(
                self.forever_path,
                {
                    "task_history": [],
                    "decision_log": [],
                    "improvements": [],
                    "updated_at": now_utc(),
                },
            ),
        )

    def update_short_term(
        self,
        session_goal: str | None = None,
        active_step: str | None = None,
        event: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update short-term session state and recent events."""
        payload = _read_json(
            self.short_path,
            {"session_goal": None, "active_steps": [], "recent_events": [], "updated_at": now_utc()},
        )
        if session_goal is not None:
            payload["session_goal"] = session_goal
        if active_step:
            payload.setdefault("active_steps", []).append(active_step)
            payload["active_steps"] = payload["active_steps"][-10:]
        if event:
            entry = dict(event)
            entry.setdefault("recorded_at", now_utc())
            payload.setdefault("recent_events", []).append(entry)
            payload["recent_events"] = payload["recent_events"][-20:]
        payload["updated_at"] = now_utc()
        _write_json(self.short_path, payload)
        return payload

    def update_long_term(
        self,
        knowledge: str | None = None,
        snippet: dict[str, Any] | None = None,
        behavior: str | None = None,
    ) -> dict[str, Any]:
        """Append reusable project knowledge and learned behaviors."""
        payload = _read_json(
            self.long_path,
            {"project_knowledge": [], "reusable_snippets": [], "learned_behaviors": [], "updated_at": now_utc()},
        )
        if knowledge:
            payload.setdefault("project_knowledge", []).append(
                {"value": knowledge, "recorded_at": now_utc()}
            )
            payload["project_knowledge"] = payload["project_knowledge"][-100:]
        if snippet:
            entry = dict(snippet)
            entry.setdefault("recorded_at", now_utc())
            payload.setdefault("reusable_snippets", []).append(entry)
            payload["reusable_snippets"] = payload["reusable_snippets"][-100:]
        if behavior:
            payload.setdefault("learned_behaviors", []).append(
                {"value": behavior, "recorded_at": now_utc()}
            )
            payload["learned_behaviors"] = payload["learned_behaviors"][-100:]
        payload["updated_at"] = now_utc()
        _write_json(self.long_path, payload)
        return payload

    def update_forever(
        self,
        task_result: dict[str, Any] | None = None,
        decision: dict[str, Any] | None = None,
        improvement: str | None = None,
    ) -> dict[str, Any]:
        """Append durable task history, decisions, and improvements."""
        payload = _read_json(
            self.forever_path,
            {"task_history": [], "decision_log": [], "improvements": [], "updated_at": now_utc()},
        )
        if task_result:
            entry = dict(task_result)
            entry.setdefault("recorded_at", now_utc())
            payload.setdefault("task_history", []).append(entry)
        if decision:
            entry = dict(decision)
            entry.setdefault("recorded_at", now_utc())
            payload.setdefault("decision_log", []).append(entry)
        if improvement:
            payload.setdefault("improvements", []).append(
                {"value": improvement, "recorded_at": now_utc()}
            )
        payload["updated_at"] = now_utc()
        _write_json(self.forever_path, payload)
        return payload

    def snapshot(self) -> dict[str, Any]:
        """Return a combined view of all three memory tiers."""
        return {
            "short_term": _read_json(self.short_path, {}),
            "long_term": _read_json(self.long_path, {}),
            "forever": _read_json(self.forever_path, {}),
        }
