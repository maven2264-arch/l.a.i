"""Bounded shell execution helpers for the LAI personal-agent shell."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DENY_PATTERNS = (
    "remove-item",
    "rd /s",
    "del /f",
    "format ",
    "shutdown ",
    "restart-computer",
    "stop-computer",
    "reg delete",
)


@dataclass(slots=True)
class SafeShellRunner:
    """Runs bounded Python and PowerShell commands with captured results."""

    workspace_root: Path
    default_timeout_seconds: int = 20
    allowed_shells: tuple[str, ...] = field(default_factory=lambda: ("python", "powershell"))

    def __post_init__(self) -> None:
        self.workspace_root.mkdir(parents=True, exist_ok=True)

    def run_python_script(
        self,
        script_path: Path,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        """Execute a Python script path and capture its result."""
        self._ensure_path_is_within_workspace(script_path)
        return self._run(
            ["python", str(script_path)],
            shell_type="python",
            timeout_seconds=timeout_seconds,
        )

    def run_powershell_script(
        self,
        script_path: Path,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        """Execute a PowerShell script path and capture its result."""
        self._ensure_path_is_within_workspace(script_path)
        return self._run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
            shell_type="powershell",
            timeout_seconds=timeout_seconds,
        )

    def run_powershell_inline(
        self,
        command: str,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        """Execute a bounded inline PowerShell command."""
        self._check_command_safety(command)
        return self._run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-Command", command],
            shell_type="powershell",
            timeout_seconds=timeout_seconds,
        )

    def _run(
        self,
        command: list[str],
        shell_type: str,
        timeout_seconds: int | None = None,
    ) -> dict[str, Any]:
        if shell_type not in self.allowed_shells:
            raise ValueError("Shell type not allowed: {0}".format(shell_type))
        timeout = timeout_seconds or self.default_timeout_seconds
        try:
            completed = subprocess.run(
                command,
                cwd=self.workspace_root,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
            return {
                "shell_type": shell_type,
                "command": list(command),
                "returncode": completed.returncode,
                "stdout": completed.stdout,
                "stderr": completed.stderr,
                "timed_out": False,
                "success": completed.returncode == 0,
            }
        except subprocess.TimeoutExpired as exc:
            return {
                "shell_type": shell_type,
                "command": list(command),
                "returncode": None,
                "stdout": exc.stdout or "",
                "stderr": exc.stderr or "",
                "timed_out": True,
                "success": False,
            }

    def _check_command_safety(self, command: str) -> None:
        lowered = command.lower()
        for pattern in DENY_PATTERNS:
            if pattern in lowered:
                raise ValueError("Command blocked by safety filter")

    def _ensure_path_is_within_workspace(self, path: Path) -> None:
        resolved_workspace = self.workspace_root.resolve()
        resolved_path = path.resolve()
        if resolved_workspace not in resolved_path.parents and resolved_path != resolved_workspace:
            raise ValueError("Script path must stay inside the workspace")
