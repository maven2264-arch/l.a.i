"""Lifecycle management for the LAI runtime."""

from __future__ import annotations

from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
from time import sleep

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.log_system.logger import get_logger
from LAI.safety.sandbox_environment import SandboxEnvironment
from LAI.server.live_monitor_server import LiveMonitorServer


@dataclass
class AgentLifecycle:
    """Coordinates process startup, monitoring, and loop execution."""

    agent: LAIAgent
    settings: Settings
    monitor: LiveMonitorServer = field(init=False)

    def __post_init__(self) -> None:
        self.logger = get_logger("lai.lifecycle")
        self.sandbox = SandboxEnvironment(self.settings)
        self.monitor = LiveMonitorServer(
            self.settings,
            self.agent.snapshot,
            self.agent.chat,
            self.agent.internet_lookup,
        )
        self.executor = ThreadPoolExecutor(max_workers=2)

    def start(self) -> None:
        self.sandbox.prepare()
        self.monitor.start()
        self.logger.info("LAI lifecycle started")

    def run(self, max_cycles: int | None = None) -> None:
        cycles = max_cycles or self.settings.max_cycles_per_run
        for i in range(cycles):
            try:
                self.executor.submit(self.agent.run_cycle).result(timeout=30)
            except TimeoutError:
                self.logger.error("Cycle %s timed out; skipping and continuing", i)
                self.agent.cycle_count += 1
                continue
            except Exception as e:
                self.logger.error("Cycle %s crashed: %s; attempting recovery", i, e, exc_info=True)
                try:
                    self.agent._crash_recovery()
                except Exception as recovery_error:
                    self.logger.error("Crash recovery failed: %s", recovery_error)
                    break
                continue

    def run_forever(self, max_cycles: int | None = None) -> None:
        cycles = 0
        while True:
            try:
                self.executor.submit(self.agent.run_cycle).result(timeout=30)
            except TimeoutError:
                self.logger.error("Cycle %s timed out; skipping and continuing", cycles)
                self.agent.cycle_count += 1
                cycles += 1
                continue
            except Exception as e:
                self.logger.error("Cycle %s crashed: %s; attempting recovery", cycles, e, exc_info=True)
                try:
                    self.agent._crash_recovery()
                except Exception as recovery_error:
                    self.logger.error("Crash recovery failed: %s", recovery_error)
                    break
                cycles += 1
                continue
            cycles += 1
            if max_cycles is not None and cycles >= max_cycles:
                break
            if self.settings.cycle_interval_sec > 0:
                sleep(self.settings.cycle_interval_sec)
