"""Generic game adapter placeholder."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from LAI.environment.civil_society import CivilSocietySimulator
from LAI.environment.world_simulator import RealLifeWorldSimulator


class GenericGameAdapter:
    """Fallback adapter for unsupported games."""

    def __init__(self) -> None:
        self.simulator = RealLifeWorldSimulator()
        self.civil_society = CivilSocietySimulator()
        self.world_state = {
            "supported": True,
            "environment": "generic",
            "player_position": [0, 64, 0],
            "inventory": {"wood": 0, "stone": 0, "credits": 12},
            "entities": [],
            "blocks": [],
            "items": [],
            "status": "idle",
            "view_direction": {"yaw": 0.0, "pitch": 0.0},
            "speech_log": [],
        }
        self.world_state = self.simulator.enrich(self.world_state, datetime.now(UTC).hour)

    def read_state(self) -> dict[str, object]:
        self.world_state = self.simulator.enrich(self.world_state, datetime.now(UTC).hour)
        state = dict(self.world_state)
        state["player_position"] = tuple(self.world_state["player_position"])
        state["inventory"] = dict(self.world_state["inventory"])
        state["entities"] = list(self.world_state["entities"])
        state["blocks"] = list(self.world_state["blocks"])
        state["items"] = list(self.world_state["items"])
        state["speech_log"] = list(self.world_state["speech_log"])
        state["view_direction"] = dict(self.world_state["view_direction"])
        state["people"] = list(self.world_state["people"])
        state["locations"] = list(self.world_state["locations"])
        state["activities"] = list(self.world_state["activities"])
        state["structures"] = list(self.world_state["structures"])
        state["citizens"] = list(self.world_state.get("citizens", []))
        state["properties"] = list(self.world_state.get("properties", []))
        state["law_system"] = dict(self.world_state.get("law_system", {}))
        state["reputation_field"] = dict(self.world_state.get("reputation_field", {}))
        state["economy_detail"] = dict(self.world_state.get("economy_detail", {}))
        state["legal_status"] = dict(self.world_state.get("legal_status", {}))
        state["opportunities"] = list(self.world_state.get("opportunities", []))
        state["city"] = dict(self.world_state.get("city", {}))
        state["districts"] = list(self.world_state.get("districts", []))
        state["buildings"] = list(self.world_state.get("buildings", []))
        state["entertainment_places"] = list(self.world_state.get("entertainment_places", []))
        state["workplaces"] = list(self.world_state.get("workplaces", []))
        state["housing"] = list(self.world_state.get("housing", []))
        state["transit_network"] = dict(self.world_state.get("transit_network", {}))
        state["nearby_people"] = list(self.world_state.get("nearby_people", []))
        state["nearby_buildings"] = list(self.world_state.get("nearby_buildings", []))
        return state

    def apply_action(self, action: dict[str, Any], result: dict[str, Any]) -> dict[str, object]:
        action_type = action.get("type")
        position = self.world_state["player_position"]
        legal_risk = self.civil_society.estimate_legal_risk(self.world_state, str(action_type))
        if legal_risk["illegal"]:
            result["legal_risk"] = legal_risk
            result["caught"] = legal_risk["detection_risk"] >= 0.63
            if result["caught"]:
                result["reward"] = min(float(result.get("reward", 0.0)) - (legal_risk["severity"] * 8), -2.0)
                result["status"] = "failed"
                result["details"] = "{0}; legal consequences followed".format(result.get("details", "Violation detected"))
            else:
                result["reward"] = float(result.get("reward", 0.0)) + 2.0
        if action_type == "explore":
            position[0] += 1
            self.world_state["status"] = "exploring"
            self.world_state["current_zone"] = self._rotate_zone()
        elif action_type == "go_home":
            self.world_state["status"] = "at_home"
            self.world_state["current_zone"] = "riverside"
            position[0] = 0
            position[2] = 0
        elif action_type == "seek_shelter":
            position[2] -= 1
            self.world_state["status"] = "sheltering"
        elif action_type == "retreat":
            position[0] -= 1
            self.world_state["status"] = "retreating"
        elif action_type == "collect_resource":
            self.world_state["inventory"]["wood"] = self.world_state["inventory"].get("wood", 0) + 1
            self.world_state["status"] = "gathering"
        elif action_type == "sleep":
            self.world_state["status"] = "sleeping"
        elif action_type == "dream":
            self.world_state["status"] = "dreaming"
        elif action_type == "speak" and result.get("speech"):
            self.world_state["speech_log"].append(result["speech"])
            self.world_state["speech_log"] = self.world_state["speech_log"][-20:]
            self.world_state["status"] = "speaking"
        elif action_type == "generate_idea" and result.get("idea"):
            self.world_state["items"].append({"type": "idea_fragment", "value": result["idea"]})
            self.world_state["status"] = "thinking"
        elif action_type == "help_person":
            self.world_state["status"] = "helping"
        elif action_type == "trade":
            self.world_state["inventory"]["stone"] = self.world_state["inventory"].get("stone", 0) + 1
            self.world_state["current_zone"] = "market_square"
            self.world_state["status"] = "trading"
        elif action_type == "build_structure":
            self.world_state["structures"].append({"name": "bench", "integrity": 1.0})
            self.world_state["status"] = "building"
        elif action_type == "play":
            self.world_state["current_zone"] = "night_row"
            self.world_state["status"] = "playing"
        elif action_type in {"eat", "drink", "work", "study", "socialize", "visit_location", "exercise", "rest"}:
            self.simulator.apply_daily_life_action(self.world_state, action_type)
            self._zone_for_daily_action(str(action_type))
        if action_type in {
            "work",
            "study",
            "eat",
            "drink",
            "play",
            "visit_location",
            "help_person",
            "socialize",
            "trade",
            "comply_with_law",
            "hide_activity",
            "trespass",
            "take_illegal_advantage",
            "avoid_authority",
            "report_truth",
        }:
            self.civil_society.apply_action(self.world_state, str(action_type), result)
        return self.read_state()

    def _zone_for_daily_action(self, action_type: str) -> None:
        zone_map = {
            "work": "financial_district",
            "study": "north_academy",
            "eat": "market_square",
            "drink": "garden_park",
            "socialize": "garden_park",
            "visit_location": self._rotate_zone(),
            "exercise": "garden_park",
            "rest": "riverside",
        }
        if action_type in zone_map:
            self.world_state["current_zone"] = zone_map[action_type]

    def _rotate_zone(self) -> str:
        zones = [
            "old_town",
            "market_square",
            "riverside",
            "north_academy",
            "industrial_yard",
            "garden_park",
            "harbor_edge",
            "night_row",
            "financial_district",
        ]
        current_zone = self.world_state.get("current_zone", zones[0])
        try:
            index = zones.index(current_zone)
        except ValueError:
            return zones[0]
        return zones[(index + 1) % len(zones)]
