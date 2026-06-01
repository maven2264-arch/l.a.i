"""Tests package."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4


def workspace_temp_path() -> Path:
    root = Path(__file__).resolve().parents[2] / ".tmp-tests"
    root.mkdir(parents=True, exist_ok=True)
    path = root / str(uuid4())
    path.mkdir(parents=True, exist_ok=True)
    return path
