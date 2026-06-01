"""Homework planning helper for LAI personal assistant behavior."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class HomeworkEngine:
    """Creates structured homework plans with optional internet context."""

    def build_plan(self, prompt: str, internet_summary: str = "") -> dict[str, Any]:
        clean = (prompt or "").strip()
        if not clean:
            return {"status": "empty", "message": "No homework topic provided."}
        steps = [
            "Understand the question and expected output.",
            "List known facts and unknown parts.",
            "Draft solution outline.",
            "Write final answer clearly.",
            "Review for errors and improve phrasing.",
        ]
        if any(word in clean.lower() for word in ("math", "equation", "algebra", "geometry")):
            steps.insert(2, "Solve step-by-step and verify calculations.")
        if any(word in clean.lower() for word in ("essay", "history", "literature")):
            steps.insert(2, "Collect supporting evidence and references.")
        return {
            "status": "ok",
            "topic": clean,
            "steps": steps,
            "internet_context": internet_summary[:500],
        }
