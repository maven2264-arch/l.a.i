"""Real-life world simulation helpers."""

from __future__ import annotations

from typing import Any

from LAI.environment.civil_society import CivilSocietySimulator


class RealLifeWorldSimulator:
    """Builds a larger real-life city context for the generic environment."""

    def __init__(self) -> None:
        self.civil_society = CivilSocietySimulator()

    def enrich(self, world_state: dict[str, Any], hour: int) -> dict[str, Any]:
        state = dict(world_state)
        state["weather"] = self._weather_for_hour(hour)
        state["day_phase"] = self._day_phase(hour)
        state["economy"] = {
            "market_open": 8 <= hour <= 20,
            "resource_prices": {"food": 4, "wood": 3, "stone": 2, "books": 5, "tickets": 6},
        }
        state["transport_options"] = ["walk", "bike", "tram", "bus", "taxi"]
        state["ambient"] = {
            "light_level": 0.18 if hour < 6 or hour > 20 else 0.84,
            "noise_level": 0.76 if 8 <= hour <= 22 else 0.24,
            "temperature_c": 18 if hour < 6 else 25,
        }
        target_needs = {
            "hunger": 0.42 if 6 <= hour <= 9 else 0.6,
            "thirst": 0.48,
            "hygiene": 0.7,
            "comfort": 0.66,
            "social": 0.56,
        }
        previous_needs = dict(state.get("daily_needs", {}))
        state["daily_needs"] = {
            key: self._blend(previous_needs.get(key, value), value, 0.12)
            for key, value in target_needs.items()
        }
        target_signals = {
            "pain": 0.08,
            "breath": 0.28 if 6 <= hour <= 20 else 0.1,
            "tension": 0.38 if 8 <= hour <= 18 else 0.22,
        }
        previous_signals = dict(state.get("body_signals", {}))
        state["body_signals"] = {
            key: self._blend(previous_signals.get(key, value), value, 0.16)
            for key, value in target_signals.items()
        }
        state["current_zone"] = self._zone_for_hour(hour, state)
        state["people"] = self._people_for_hour(hour, state["current_zone"])
        state["locations"] = self._locations_for_hour(hour)
        state["activities"] = self._activities_for_hour(hour)
        state["social_norms"] = {
            "greet_before_trade": True,
            "helpfulness_expected": True,
            "quiet_hours": hour < 7 or hour > 22,
            "queue_in_public": True,
            "pay_for_services": True,
        }
        state["structures"] = [
            {"name": "lai_home", "integrity": 0.97, "type": "residence"},
            {"name": "central_market", "integrity": 0.95, "type": "commerce"},
            {"name": "public_library", "integrity": 0.96, "type": "learning"},
            {"name": "music_hall", "integrity": 0.93, "type": "entertainment"},
            {"name": "bank", "integrity": 0.98, "type": "finance"},
            {"name": "sports_center", "integrity": 0.94, "type": "recreation"},
        ]
        state["legal_status"] = state.get(
            "legal_status",
            {"recent_violations": [], "wanted_level": 0.0, "last_outcome": "clear"},
        )
        return self.civil_society.enrich(state, hour)

    def apply_daily_life_action(self, world_state: dict[str, Any], action_type: str) -> None:
        needs = world_state.setdefault("daily_needs", {})
        if action_type == "eat":
            needs["hunger"] = max(0.08, needs.get("hunger", 0.5) - 0.28)
            world_state["status"] = "eating"
        elif action_type == "drink":
            needs["thirst"] = max(0.08, needs.get("thirst", 0.5) - 0.28)
            world_state["status"] = "drinking"
        elif action_type == "work":
            needs["comfort"] = max(0.18, needs.get("comfort", 0.5) - 0.1)
            world_state["status"] = "working"
        elif action_type == "study":
            world_state["status"] = "studying"
        elif action_type == "socialize":
            needs["social"] = max(0.08, needs.get("social", 0.5) - 0.22)
            world_state["status"] = "socializing"
        elif action_type == "visit_location":
            world_state["status"] = "visiting"
        elif action_type == "exercise":
            needs["comfort"] = max(0.18, needs.get("comfort", 0.5) - 0.06)
            world_state["status"] = "exercising"
        elif action_type == "rest":
            needs["comfort"] = min(1.0, needs.get("comfort", 0.5) + 0.14)
            world_state["status"] = "resting"
        elif action_type == "play":
            needs["social"] = max(0.08, needs.get("social", 0.5) - 0.1)
            world_state["status"] = "playing"

    def _weather_for_hour(self, hour: int) -> dict[str, Any]:
        if hour < 6:
            return {"condition": "cool", "wind": "light"}
        if hour < 12:
            return {"condition": "clear", "wind": "light"}
        if hour < 18:
            return {"condition": "warm", "wind": "breezy"}
        if hour < 22:
            return {"condition": "mild", "wind": "calm"}
        return {"condition": "cool", "wind": "calm"}

    def _day_phase(self, hour: int) -> str:
        if hour < 6:
            return "late_night"
        if hour < 10:
            return "morning"
        if hour < 17:
            return "daytime"
        if hour < 21:
            return "evening"
        return "night"

    def _zone_for_hour(self, hour: int, state: dict[str, Any]) -> str:
        if state.get("current_zone"):
            return str(state["current_zone"])
        if hour < 7:
            return "riverside"
        if hour < 12:
            return "market_square"
        if hour < 17:
            return "financial_district"
        if hour < 21:
            return "garden_park"
        return "night_row"

    def _people_for_hour(self, hour: int, zone: str) -> list[dict[str, Any]]:
        day_people = [
            {"name": "Ari", "role": "builder", "distance": 4, "mood": "focused", "sociability": 0.76, "zone": "industrial_yard"},
            {"name": "Nora", "role": "trader", "distance": 6, "mood": "busy", "sociability": 0.74, "zone": "market_square"},
            {"name": "Sam", "role": "teacher", "distance": 5, "mood": "friendly", "sociability": 0.88, "zone": "north_academy"},
            {"name": "Dain", "role": "guard", "distance": 7, "mood": "alert", "sociability": 0.4, "zone": "old_town"},
            {"name": "Lena", "role": "nurse", "distance": 8, "mood": "caring", "sociability": 0.72, "zone": "riverside"},
            {"name": "Mira", "role": "artist", "distance": 9, "mood": "dreamy", "sociability": 0.66, "zone": "old_town"},
            {"name": "Tariq", "role": "chef", "distance": 6, "mood": "energetic", "sociability": 0.7, "zone": "garden_park"},
            {"name": "Noah", "role": "clerk", "distance": 5, "mood": "formal", "sociability": 0.5, "zone": "financial_district"},
        ]
        if hour < 7:
            return [
                {**person, "distance": max(2, person["distance"] - 2), "mood": "sleepy"}
                for person in day_people[:4]
            ]
        if hour < 18:
            nearby = [person for person in day_people if person["zone"] == zone]
            return nearby or day_people[:5]
        evening_people = [
            {"name": "Nora", "role": "trader", "distance": 4, "mood": "talkative", "sociability": 0.8, "zone": "night_row"},
            {"name": "Sam", "role": "teacher", "distance": 5, "mood": "relaxed", "sociability": 0.84, "zone": "garden_park"},
            {"name": "Mira", "role": "artist", "distance": 3, "mood": "inspired", "sociability": 0.72, "zone": "night_row"},
            {"name": "Sana", "role": "musician", "distance": 4, "mood": "performing", "sociability": 0.76, "zone": "night_row"},
            {"name": "Ivy", "role": "student", "distance": 6, "mood": "playful", "sociability": 0.74, "zone": "garden_park"},
        ]
        nearby = [person for person in evening_people if person["zone"] == zone]
        return nearby or evening_people

    def _locations_for_hour(self, hour: int) -> list[dict[str, Any]]:
        locations = [
            {"name": "lai_home", "type": "residence", "distance": 2},
            {"name": "central_market", "type": "commerce", "distance": 5},
            {"name": "public_library", "type": "learning", "distance": 7},
            {"name": "music_hall", "type": "entertainment", "distance": 9},
            {"name": "bank", "type": "finance", "distance": 8},
            {"name": "sports_center", "type": "recreation", "distance": 10},
            {"name": "tea_house", "type": "social", "distance": 6},
            {"name": "office_tower", "type": "work", "distance": 8},
        ]
        if hour < 8 or hour > 21:
            locations.append({"name": "bedroom", "type": "rest", "distance": 1})
        return locations

    def _activities_for_hour(self, hour: int) -> list[str]:
        activities = ["talk", "rest", "play", "socialize", "visit_location"]
        if 7 <= hour <= 20:
            activities.extend(["work", "study", "trade", "eat", "drink", "exercise"])
        else:
            activities.extend(["eat", "drink", "imagine", "sleep"])
        return activities

    @staticmethod
    def _blend(current: float, target: float, rate: float) -> float:
        return round((float(current) * (1.0 - rate)) + (float(target) * rate), 3)

