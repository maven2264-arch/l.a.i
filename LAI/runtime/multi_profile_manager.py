"""Multi-profile runtime manager for running LAI and BAI simultaneously."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from typing import Any


class MultiProfileManager:
    """Manages multiple agent profiles running concurrently."""

    def __init__(self, project_root: Path | None = None) -> None:
        self.project_root = project_root or Path(__file__).resolve().parents[2]
        self.profiles: dict[str, subprocess.Popen[bytes]] = {}
        self.profile_ports: dict[str, int] = {
            "lai": 8765,
            "bai": 8766,
        }

    def start_profile(self, profile: str) -> bool:
        """Start a profile runtime."""
        if profile in self.profiles and self.profiles[profile].poll() is None:
            return True
        
        port = self.profile_ports.get(profile, 8765)
        cmd = [
            sys.executable,
            "-m",
            "LAI.main",
            "--profile",
            profile,
            "--always-on",
        ]
        
        env = {
            "LAI_MONITOR_PORT": str(port),
        }
        
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=str(self.project_root),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
                close_fds=True,
            )
            self.profiles[profile] = proc
            return True
        except Exception as e:
            print(f"Failed to start {profile}: {e}")
            return False

    def stop_profile(self, profile: str) -> bool:
        """Stop a profile runtime."""
        if profile not in self.profiles:
            return False
        
        proc = self.profiles[profile]
        if proc.poll() is not None:
            del self.profiles[profile]
            return True
        
        try:
            proc.terminate()
            proc.wait(timeout=5)
            del self.profiles[profile]
            return True
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            del self.profiles[profile]
            return False

    def get_profile_status(self, profile: str) -> dict[str, Any]:
        """Get status of a profile."""
        if profile not in self.profiles:
            return {"status": "not_running", "port": self.profile_ports.get(profile)}
        
        proc = self.profiles[profile]
        if proc.poll() is None:
            return {
                "status": "running",
                "port": self.profile_ports.get(profile),
                "pid": proc.pid,
            }
        else:
            return {
                "status": "crashed",
                "port": self.profile_ports.get(profile),
                "exit_code": proc.returncode,
            }

    def get_all_profiles_status(self) -> dict[str, dict[str, Any]]:
        """Get status of all profiles."""
        return {profile: self.get_profile_status(profile) for profile in self.profile_ports}

    def restart_crashed_profiles(self) -> list[str]:
        """Restart any crashed profiles."""
        restarted = []
        for profile in self.profile_ports:
            status = self.get_profile_status(profile)
            if status["status"] == "crashed":
                if self.start_profile(profile):
                    restarted.append(profile)
                    time.sleep(1)
        return restarted

    def stop_all(self) -> None:
        """Stop all profiles."""
        for profile in list(self.profiles.keys()):
            self.stop_profile(profile)
