"""Environment reader for collecting agent state."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime

from LAI.config.settings import Settings
from LAI.environment.screen_capture import ScreenCapture
from LAI.games.generic_game_adapter import GenericGameAdapter
from LAI.games.minecraft_adapter import MinecraftAdapter
from LAI.games.strategy_game_adapter import StrategyGameAdapter
from LAI.games.survival_game_adapter import SurvivalGameAdapter
from LAI.perception.vision_system import VisionSystem


@dataclass
class EnvironmentReader:
    """Reads environment signals from a game or simulation bridge."""

    settings: Settings
    vision_system: VisionSystem = field(default_factory=VisionSystem)
    screen_capture: ScreenCapture | None = None
    generic_adapter: GenericGameAdapter = field(default_factory=GenericGameAdapter)
    minecraft_adapter: MinecraftAdapter = field(default_factory=MinecraftAdapter)
    strategy_adapter: StrategyGameAdapter = field(default_factory=StrategyGameAdapter)
    survival_adapter: SurvivalGameAdapter = field(default_factory=SurvivalGameAdapter)

    def __post_init__(self) -> None:
        if self.screen_capture is None:
            self.screen_capture = ScreenCapture(
                width=self.settings.capture_width,
                height=self.settings.capture_height,
                source=self.settings.environment_mode,
            )

    def read(self) -> dict[str, object]:
        current_hour = datetime.now(UTC).hour
        frame = self.screen_capture.capture()
        adapter_state = self._read_adapter_state()
        vision = self.vision_system.analyze_frame(frame)
        classified_entities = self.vision_system.classifier.classify_entities(adapter_state.get("entities", []))
        classified_blocks = self.vision_system.classifier.classify_blocks(adapter_state.get("blocks", []))
        classified_people = self.vision_system.classifier.classify_people(adapter_state.get("people", []))
        threat_summary = self.vision_system.classifier.summarize_threats(classified_entities)
        social_signal_summary = self.vision_system.classifier.summarize_social_signals(classified_people)
        vision["threat_summary"] = threat_summary
        vision["social_signal_summary"] = social_signal_summary
        return {
            "player_position": adapter_state.get("player_position", (0, 64, 0)),
            "inventory": adapter_state.get("inventory", {}),
            "entities": classified_entities,
            "blocks": classified_blocks,
            "items": adapter_state.get("items", []),
            "people": classified_people,
            "citizens": adapter_state.get("citizens", []),
            "locations": adapter_state.get("locations", []),
            "activities": adapter_state.get("activities", []),
            "structures": adapter_state.get("structures", []),
            "properties": adapter_state.get("properties", []),
            "weather": adapter_state.get("weather", {}),
            "day_phase": adapter_state.get("day_phase"),
            "economy": adapter_state.get("economy", {}),
            "economy_detail": adapter_state.get("economy_detail", {}),
            "city": adapter_state.get("city", {}),
            "districts": adapter_state.get("districts", []),
            "buildings": adapter_state.get("buildings", []),
            "entertainment_places": adapter_state.get("entertainment_places", []),
            "workplaces": adapter_state.get("workplaces", []),
            "housing": adapter_state.get("housing", []),
            "transit_network": adapter_state.get("transit_network", {}),
            "nearby_people": adapter_state.get("nearby_people", []),
            "nearby_buildings": adapter_state.get("nearby_buildings", []),
            "transport_options": adapter_state.get("transport_options", []),
            "ambient": adapter_state.get("ambient", {}),
            "daily_needs": adapter_state.get("daily_needs", {}),
            "body_signals": adapter_state.get("body_signals", {}),
            "social_norms": adapter_state.get("social_norms", {}),
            "law_system": adapter_state.get("law_system", {}),
            "reputation_field": adapter_state.get("reputation_field", {}),
            "legal_status": adapter_state.get("legal_status", {}),
            "opportunities": adapter_state.get("opportunities", []),
            "status": adapter_state.get("status", "idle"),
            "time": "night" if current_hour < 6 or current_hour > 18 else "day",
            "vision": vision,
            "frame": frame,
            "environment": adapter_state.get("environment", self.settings.environment_mode),
            "perception_source": self.settings.environment_mode,
            "threat_level": threat_summary["threat_level"],
            "face_pose_summary": social_signal_summary,
            "world_model": {
                "year": self.settings.simulation_year,
                "era": "real_world_simulation",
                "internet_level": "web_2010_style",
            },
        }

    def _read_adapter_state(self) -> dict[str, object]:
        if self.settings.environment_mode == "minecraft":
            return self.minecraft_adapter.read_state()
        if self.settings.environment_mode == "strategy":
            return self.strategy_adapter.read_state()
        if self.settings.environment_mode == "survival":
            return self.survival_adapter.read_state()
        return self.generic_adapter.read_state()
