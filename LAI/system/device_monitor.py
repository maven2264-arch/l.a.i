"""Device and application status monitoring."""

from __future__ import annotations

import os
import platform
import psutil
import socket
import subprocess
import sys
from typing import Any


class DeviceStatusMonitor:
    """Monitors system capabilities and application availability."""

    def __init__(self) -> None:
        self.platform_info = self._get_platform_info()

    @staticmethod
    def _get_platform_info() -> dict[str, str]:
        """Get platform information."""
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }

    def check_network(self) -> dict[str, Any]:
        """Check network connectivity."""
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            internet = True
        except (socket.timeout, socket.error):
            internet = False
        
        return {
            "internet_connected": internet,
            "hostname": socket.gethostname(),
            "interfaces": psutil.net_if_addrs() if hasattr(psutil, 'net_if_addrs') else {},
        }

    def check_system_resources(self) -> dict[str, Any]:
        """Check available system resources."""
        cpu_percent = psutil.cpu_percent(interval=1) if hasattr(psutil, 'cpu_percent') else 0
        memory = psutil.virtual_memory() if hasattr(psutil, 'virtual_memory') else None
        disk = psutil.disk_usage('/') if hasattr(psutil, 'disk_usage') else None
        
        return {
            "cpu_percent": cpu_percent,
            "memory": {
                "total_mb": memory.total / (1024 ** 2) if memory else 0,
                "used_mb": memory.used / (1024 ** 2) if memory else 0,
                "available_mb": memory.available / (1024 ** 2) if memory else 0,
                "percent": memory.percent if memory else 0,
            } if memory else {},
            "disk": {
                "total_gb": disk.total / (1024 ** 3) if disk else 0,
                "used_gb": disk.used / (1024 ** 3) if disk else 0,
                "free_gb": disk.free / (1024 ** 3) if disk else 0,
                "percent": disk.percent if disk else 0,
            } if disk else {},
        }

    def check_application_availability(self) -> dict[str, bool]:
        """Check if common applications are available."""
        apps = {}
        
        app_commands = {
            "python": [sys.executable, "--version"],
            "git": ["git", "--version"],
            "node": ["node", "--version"],
            "npm": ["npm", "--version"],
            "docker": ["docker", "--version"],
        }
        
        for app_name, cmd in app_commands.items():
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
                apps[app_name] = True
            except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
                apps[app_name] = False
        
        return apps

    def check_file_permissions(self, path: str | None = None) -> dict[str, bool]:
        """Check file system permissions."""
        test_path = path or os.path.expanduser("~")
        
        return {
            "can_read": os.access(test_path, os.R_OK),
            "can_write": os.access(test_path, os.W_OK),
            "can_execute": os.access(test_path, os.X_OK),
        }

    def check_clipboard_access(self) -> dict[str, bool]:
        """Check clipboard access capabilities."""
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            try:
                clip_content = root.clipboard_get()
                can_read = True
            except Exception:
                can_read = False
            
            try:
                root.clipboard_clear()
                root.clipboard_append("test")
                can_write = True
            except Exception:
                can_write = False
            
            root.destroy()
            return {"can_read": can_read, "can_write": can_write}
        except ImportError:
            return {"can_read": False, "can_write": False}

    def get_full_status(self) -> dict[str, Any]:
        """Get comprehensive device status."""
        return {
            "platform": self.platform_info,
            "network": self.check_network(),
            "resources": self.check_system_resources(),
            "applications": self.check_application_availability(),
            "permissions": self.check_file_permissions(),
            "clipboard": self.check_clipboard_access(),
        }
