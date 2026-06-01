"""Desktop launcher for zero-command LAI startup."""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765


def state_url(profile: str, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> str:
    return "http://{0}:{1}/state?profile={2}".format(host, port, profile)


def board_url(project_root: Path | None = None) -> str:
    root = project_root or PROJECT_ROOT
    return (root / "index.html").resolve().as_uri()


def runtime_command(profile: str) -> list[str]:
    return [sys.executable, "-m", "LAI.main", "--profile", profile, "--always-on"]


def runtime_ready(profile: str, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, timeout_sec: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(state_url(profile, host=host, port=port), timeout=timeout_sec) as response:
            return int(getattr(response, "status", 0)) == 200
    except (urllib.error.URLError, OSError, TimeoutError):
        return False


def start_runtime(profile: str, project_root: Path | None = None) -> subprocess.Popen[bytes]:
    root = project_root or PROJECT_ROOT
    creationflags = 0
    if sys.platform.startswith("win"):
        creationflags = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
    return subprocess.Popen(
        runtime_command(profile),
        cwd=str(root),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        creationflags=creationflags,
        close_fds=True,
    )


def wait_for_runtime(
    profile: str,
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    attempts: int = 24,
    sleep_sec: float = 0.5,
) -> bool:
    for _ in range(max(1, attempts)):
        if runtime_ready(profile, host=host, port=port):
            return True
        time.sleep(sleep_sec)
    return runtime_ready(profile, host=host, port=port, timeout_sec=1.5)


def launch_desktop(
    profile: str = "lai",
    project_root: Path | None = None,
    open_browser: bool = True,
) -> dict[str, Any]:
    root = project_root or PROJECT_ROOT
    started_runtime = False
    ready = runtime_ready(profile)
    if not ready:
        start_runtime(profile, project_root=root)
        started_runtime = True
        ready = wait_for_runtime(profile)
    target_url = board_url(root)
    if open_browser:
        webbrowser.open(target_url)
    return {
        "profile": profile,
        "started_runtime": started_runtime,
        "ready": ready,
        "board_url": target_url,
        "state_url": state_url(profile),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Launch LAI desktop experience.")
    parser.add_argument("--profile", choices=["lai", "bai"], default="lai")
    parser.add_argument("--no-open", action="store_true", help="Start/check runtime without opening the board.")
    args = parser.parse_args()
    launch_desktop(profile=args.profile, open_browser=not args.no_open)


if __name__ == "__main__":
    main()
