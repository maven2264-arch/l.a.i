"""Runtime settings for the LAI system."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class Settings:
    """Centralized configuration shared across LAI modules."""

    project_root: Path = field(default_factory=lambda: Path(__file__).resolve().parents[1])
    data_dir: Path = field(init=False)
    memory_file: Path = field(init=False)
    personality_file: Path = field(init=False)
    live_feed_file: Path = field(init=False)
    snapshot_file: Path = field(init=False)
    host: str = "127.0.0.1"
    monitor_port: int = 8765
    max_short_term_memories: int = 8
    max_long_term_memories: int = 40
    max_cycles_per_run: int = 1
    cpu_soft_limit_percent: float = 85.0
    memory_soft_limit_mb: int = 512
    neutral_emotion_value: float = 0.5
    agent_name: str = "LAI"
    agent_profile: str = "lai"
    kill_switch_file: str = ".lai.kill"
    environment_mode: str = "generic"
    capture_width: int = 1280
    capture_height: int = 720
    planning_depth: int = 3
    dashboard_enabled: bool = True
    async_reflection: bool = True
    curiosity_base_rate: float = 0.08
    curiosity_reward_bonus: int = 3
    decision_history_limit: int = 10
    performance_history_limit: int = 10
    internet_enabled: bool = True
    internet_timeout_sec: float = 4.0
    always_on_mode: bool = False
    cycle_interval_sec: float = 1.5
    startup_autorun_enabled: bool = True
    gc_interval_cycles: int = 5
    max_last_result_size: int = 2
    simulation_year: int = 2010
    app_control_enabled: bool = True

    def __post_init__(self) -> None:
        self.agent_profile = (self.agent_profile or "lai").strip().lower()
        if self.agent_profile == "bai" and self.agent_name == "LAI":
            self.agent_name = "BAI"
        elif self.agent_profile == "lai" and self.agent_name == "BAI":
            self.agent_name = "LAI"
        profile_suffix = "" if self.agent_profile == "lai" else "_{0}".format(self.agent_profile)
        self.data_dir = self.project_root / "data"
        self.memory_file = self.data_dir / "memories{0}.json".format(profile_suffix)
        self.personality_file = self.data_dir / "personality{0}.json".format(profile_suffix)
        self.live_feed_file = self.data_dir / "live_feed{0}.json".format(profile_suffix)
        self.snapshot_file = self.data_dir / "snapshot{0}.json".format(profile_suffix)
