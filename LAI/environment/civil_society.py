"""Digital society and civil-law simulation helpers."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class CivilSocietySimulator:
    """Adds a larger city, money, law, reputation, and daily routines to the world."""

    def enrich(self, world_state: dict[str, Any], hour: int) -> dict[str, Any]:
        state = deepcopy(world_state)
        city = self._city_layout()
        state["city"] = city
        state["districts"] = city["districts"]
        state["buildings"] = city["buildings"]
        state["entertainment_places"] = city["entertainment_places"]
        state["workplaces"] = city["workplaces"]
        state["housing"] = city["housing"]
        state["transit_network"] = city["transit_network"]
        state["citizens"] = self._citizens_for_hour(hour)
        state["properties"] = self._properties()
        state["economy_detail"] = {
            "currency": "credits",
            "base_wage": 14,
            "rent_level": 22,
            "food_cost": 4,
            "drink_cost": 2,
            "study_cost": 3,
            "fun_cost": 5,
            "scarcity_index": 0.33,
        }
        state["law_system"] = {
            "laws": [
                {"name": "theft", "severity": 0.7, "detection": 0.58, "sanction": "fine_or_detention"},
                {"name": "trespass", "severity": 0.45, "detection": 0.52, "sanction": "warning_or_fine"},
                {"name": "fraud", "severity": 0.68, "detection": 0.44, "sanction": "fine_or_restriction"},
                {"name": "assault", "severity": 0.92, "detection": 0.74, "sanction": "detention"},
                {"name": "curfew_violation", "severity": 0.35, "detection": 0.6, "sanction": "warning"},
            ],
            "enforcement_level": 0.6,
            "surveillance_level": 0.5,
            "quiet_hours": hour < 7 or hour > 21,
        }
        state["reputation_field"] = state.get(
            "reputation_field",
            {
                "public_trust": 0.5,
                "suspicion": 0.2,
                "visibility": 0.5,
                "professional_reputation": 0.45,
                "social_reputation": 0.48,
            },
        )
        state["opportunities"] = self._opportunities_for_hour(hour)
        state["nearby_people"] = self._nearby_people(state)
        state["nearby_buildings"] = self._nearby_buildings(state)
        return state

    def apply_action(self, world_state: dict[str, Any], action_type: str, result: dict[str, Any]) -> None:
        reputation = world_state.setdefault(
            "reputation_field",
            {
                "public_trust": 0.5,
                "suspicion": 0.2,
                "visibility": 0.5,
                "professional_reputation": 0.45,
                "social_reputation": 0.48,
            },
        )
        economy = world_state.setdefault(
            "economy_detail",
            {
                "currency": "credits",
                "base_wage": 14,
                "rent_level": 22,
                "food_cost": 4,
                "drink_cost": 2,
                "study_cost": 3,
                "fun_cost": 5,
            },
        )
        inventory = world_state.setdefault("inventory", {})
        inventory.setdefault("credits", 30)
        before_credits = float(inventory.get("credits", 0))
        legal_status = world_state.setdefault(
            "legal_status",
            {"recent_violations": [], "wanted_level": 0.0, "last_outcome": "clear"},
        )

        if action_type == "work":
            job_bonus = 4 if world_state.get("current_zone") in {"financial_district", "industrial_yard"} else 0
            inventory["credits"] += economy.get("base_wage", 14) + job_bonus
            world_state["status"] = "working"
            reputation["public_trust"] = self._clamp(reputation["public_trust"] + 0.03)
            reputation["professional_reputation"] = self._clamp(reputation["professional_reputation"] + 0.04)
        elif action_type == "trade":
            inventory["credits"] += 6
            world_state["status"] = "trading"
            reputation["public_trust"] = self._clamp(reputation["public_trust"] + 0.02)
            reputation["professional_reputation"] = self._clamp(reputation["professional_reputation"] + 0.03)
        elif action_type == "study":
            inventory["credits"] = max(0, inventory["credits"] - economy.get("study_cost", 3))
            world_state["status"] = "studying"
            reputation["professional_reputation"] = self._clamp(reputation["professional_reputation"] + 0.02)
        elif action_type == "eat":
            inventory["credits"] = max(0, inventory["credits"] - economy.get("food_cost", 4))
            world_state["status"] = "eating"
        elif action_type == "drink":
            inventory["credits"] = max(0, inventory["credits"] - economy.get("drink_cost", 2))
            world_state["status"] = "drinking"
        elif action_type == "play":
            inventory["credits"] = max(0, inventory["credits"] - economy.get("fun_cost", 5))
            world_state["status"] = "playing"
            reputation["social_reputation"] = self._clamp(reputation["social_reputation"] + 0.02)
        elif action_type == "socialize":
            world_state["status"] = "socializing"
            reputation["social_reputation"] = self._clamp(reputation["social_reputation"] + 0.03)
        elif action_type == "visit_location":
            inventory["credits"] = max(0, inventory["credits"] - 1)
            world_state["status"] = "visiting"
        elif action_type == "help_person":
            reputation["social_reputation"] = self._clamp(reputation["social_reputation"] + 0.05)
            reputation["public_trust"] = self._clamp(reputation["public_trust"] + 0.03)
            world_state["status"] = "helping"
        elif action_type == "comply_with_law":
            legal_status["last_outcome"] = "complied"
            reputation["public_trust"] = self._clamp(reputation["public_trust"] + 0.04)
            reputation["suspicion"] = self._clamp(reputation["suspicion"] - 0.04)
            world_state["status"] = "complying"
        elif action_type == "hide_activity":
            legal_status["last_outcome"] = "concealed"
            reputation["visibility"] = self._clamp(reputation["visibility"] - 0.06)
            reputation["suspicion"] = self._clamp(reputation["suspicion"] + 0.03)
            world_state["status"] = "hiding"
        elif action_type == "trespass":
            self._register_violation(world_state, "trespass", caught=result.get("caught", False))
            world_state["status"] = "trespassing"
        elif action_type == "take_illegal_advantage":
            inventory["credits"] += 12
            self._register_violation(world_state, "theft", caught=result.get("caught", False))
            world_state["status"] = "taking_advantage"
        elif action_type == "avoid_authority":
            legal_status["last_outcome"] = "avoided"
            reputation["suspicion"] = self._clamp(reputation["suspicion"] + 0.05)
            world_state["status"] = "avoiding"
        elif action_type == "report_truth":
            legal_status["last_outcome"] = "reported"
            reputation["public_trust"] = self._clamp(reputation["public_trust"] + 0.05)
            reputation["suspicion"] = self._clamp(reputation["suspicion"] - 0.05)
            world_state["status"] = "reporting"

        after_credits = float(inventory.get("credits", 0))
        result["money_delta"] = round(after_credits - before_credits, 2)

    def _register_violation(self, world_state: dict[str, Any], law_name: str, caught: bool) -> None:
        legal_status = world_state.setdefault(
            "legal_status",
            {"recent_violations": [], "wanted_level": 0.0, "last_outcome": "clear"},
        )
        legal_status["recent_violations"].append(law_name)
        legal_status["recent_violations"] = legal_status["recent_violations"][-6:]
        if caught:
            legal_status["wanted_level"] = self._clamp(legal_status["wanted_level"] + 0.18)
            legal_status["last_outcome"] = "caught"
        else:
            legal_status["wanted_level"] = self._clamp(legal_status["wanted_level"] + 0.05)
            legal_status["last_outcome"] = "escaped"

    def estimate_legal_risk(self, world_state: dict[str, Any], action_type: str) -> dict[str, Any]:
        law_system = world_state.get("law_system", {})
        laws = {law["name"]: law for law in law_system.get("laws", [])}
        surveillance = float(law_system.get("surveillance_level", 0.4))
        citizens = world_state.get("citizens", [])
        witnesses = sum(
            1 for citizen in citizens if citizen.get("location") == world_state.get("current_zone", "market_square")
        )
        if action_type == "trespass":
            law = laws.get("trespass", {"severity": 0.4, "detection": 0.5})
        elif action_type == "take_illegal_advantage":
            law = laws.get("theft", {"severity": 0.7, "detection": 0.55})
        else:
            return {"illegal": False, "detection_risk": 0.0, "severity": 0.0, "witnesses": witnesses}
        detection = min(1.0, float(law["detection"]) + (witnesses * 0.04) + (surveillance * 0.22))
        return {
            "illegal": True,
            "law": law.get("name", action_type),
            "severity": round(float(law.get("severity", 0.5)), 3),
            "detection_risk": round(detection, 3),
            "witnesses": witnesses,
        }

    def _city_layout(self) -> dict[str, Any]:
        districts = [
            {"name": "old_town", "theme": "historic", "population": 180},
            {"name": "market_square", "theme": "commerce", "population": 260},
            {"name": "riverside", "theme": "residential", "population": 210},
            {"name": "north_academy", "theme": "learning", "population": 140},
            {"name": "industrial_yard", "theme": "work", "population": 170},
            {"name": "garden_park", "theme": "recreation", "population": 120},
            {"name": "harbor_edge", "theme": "logistics", "population": 150},
            {"name": "night_row", "theme": "entertainment", "population": 90},
            {"name": "financial_district", "theme": "offices", "population": 130},
        ]
        buildings = [
            {"name": "lai_home", "district": "riverside", "type": "residence", "floors": 2},
            {"name": "ari_house", "district": "riverside", "type": "residence", "floors": 2},
            {"name": "nora_house", "district": "old_town", "type": "residence", "floors": 2},
            {"name": "sam_house", "district": "north_academy", "type": "residence", "floors": 1},
            {"name": "central_market", "district": "market_square", "type": "commerce", "floors": 2},
            {"name": "public_library", "district": "north_academy", "type": "learning", "floors": 3},
            {"name": "city_school", "district": "north_academy", "type": "learning", "floors": 2},
            {"name": "metal_workshop", "district": "industrial_yard", "type": "work", "floors": 1},
            {"name": "repair_garage", "district": "industrial_yard", "type": "work", "floors": 1},
            {"name": "harbor_office", "district": "harbor_edge", "type": "work", "floors": 2},
            {"name": "cinema", "district": "night_row", "type": "entertainment", "floors": 1},
            {"name": "arcade", "district": "night_row", "type": "entertainment", "floors": 1},
            {"name": "music_hall", "district": "night_row", "type": "entertainment", "floors": 1},
            {"name": "city_hall", "district": "old_town", "type": "civic", "floors": 3},
            {"name": "bank", "district": "financial_district", "type": "finance", "floors": 5},
            {"name": "office_tower", "district": "financial_district", "type": "work", "floors": 8},
            {"name": "sports_center", "district": "garden_park", "type": "recreation", "floors": 2},
            {"name": "tea_house", "district": "garden_park", "type": "social", "floors": 1},
        ]
        return {
            "name": "Aster City",
            "scale": "large_city",
            "districts": districts,
            "buildings": buildings,
            "entertainment_places": [building for building in buildings if building["type"] in {"entertainment", "social", "recreation"}],
            "workplaces": [building for building in buildings if building["type"] in {"work", "commerce", "finance"}],
            "housing": [building for building in buildings if building["type"] == "residence"],
            "transit_network": {
                "modes": ["walk", "bike", "tram", "bus", "taxi"],
                "hub": "market_square",
            },
        }

    def _citizens_for_hour(self, hour: int) -> list[dict[str, Any]]:
        schedules = {
            "late": [
                ("Ari", "builder", "ari_house", "sleep", 0.2),
                ("Nora", "trader", "nora_house", "sleep", 0.2),
                ("Sam", "teacher", "sam_house", "sleep", 0.3),
                ("Dain", "guard", "city_hall", "patrol", 0.9),
                ("Lena", "nurse", "riverside_clinic", "night_shift", 0.5),
                ("Omar", "driver", "harbor_edge", "delivery", 0.25),
                ("Mira", "artist", "old_town", "dreaming", 0.15),
                ("Tariq", "chef", "tea_house", "cleanup", 0.2),
            ],
            "day": [
                ("Ari", "builder", "metal_workshop", "work", 0.2),
                ("Nora", "trader", "central_market", "trade", 0.3),
                ("Sam", "teacher", "city_school", "teach", 0.35),
                ("Dain", "guard", "market_square", "patrol", 0.9),
                ("Lena", "nurse", "riverside_clinic", "care", 0.5),
                ("Omar", "driver", "harbor_office", "delivery", 0.25),
                ("Mira", "artist", "old_town", "paint", 0.15),
                ("Tariq", "chef", "tea_house", "cook", 0.2),
                ("Noah", "clerk", "bank", "service", 0.35),
                ("Sana", "musician", "music_hall", "rehearse", 0.12),
                ("Ivy", "student", "public_library", "study", 0.08),
                ("Rami", "mechanic", "repair_garage", "repair", 0.22),
            ],
            "evening": [
                ("Ari", "builder", "garden_park", "rest", 0.2),
                ("Nora", "trader", "central_market", "close_shop", 0.3),
                ("Sam", "teacher", "public_library", "read", 0.35),
                ("Dain", "guard", "night_row", "patrol", 0.9),
                ("Lena", "nurse", "tea_house", "relax", 0.5),
                ("Omar", "driver", "garden_park", "rest", 0.25),
                ("Mira", "artist", "music_hall", "perform", 0.15),
                ("Tariq", "chef", "tea_house", "host", 0.2),
                ("Noah", "clerk", "cinema", "watch", 0.35),
                ("Sana", "musician", "music_hall", "perform", 0.12),
                ("Ivy", "student", "arcade", "play", 0.08),
                ("Rami", "mechanic", "sports_center", "exercise", 0.22),
            ],
        }
        key = "late" if hour < 7 else "day" if hour < 18 else "evening"
        citizens: list[dict[str, Any]] = []
        for name, role, location, schedule, authority in schedules[key]:
            citizens.append(
                {
                    "name": name,
                    "role": role,
                    "location": location,
                    "schedule": schedule,
                    "authority": authority,
                    "home": self._home_for(name),
                    "income_band": self._income_for(role),
                }
            )
        return citizens

    def _properties(self) -> list[dict[str, Any]]:
        return [
            {"name": "lai_home", "owner": "LAI", "type": "residence", "public_access": False},
            {"name": "ari_house", "owner": "Ari", "type": "residence", "public_access": False},
            {"name": "nora_house", "owner": "Nora", "type": "residence", "public_access": False},
            {"name": "sam_house", "owner": "Sam", "type": "residence", "public_access": False},
            {"name": "central_market", "owner": "town", "type": "commerce", "public_access": True},
            {"name": "public_library", "owner": "town", "type": "learning", "public_access": True},
            {"name": "metal_workshop", "owner": "Ari", "type": "work", "public_access": False},
            {"name": "bank", "owner": "city", "type": "finance", "public_access": True},
            {"name": "storage_room", "owner": "town", "type": "restricted", "public_access": False},
        ]

    def _opportunities_for_hour(self, hour: int) -> list[dict[str, Any]]:
        opportunities = [
            {"type": "job", "location": "metal_workshop", "value": 12},
            {"type": "job", "location": "office_tower", "value": 16},
            {"type": "study", "location": "public_library", "value": 6},
            {"type": "social", "location": "tea_house", "value": 5},
            {"type": "exercise", "location": "sports_center", "value": 4},
            {"type": "creative", "location": "music_hall", "value": 7},
        ]
        if 8 <= hour <= 19:
            opportunities.extend(
                [
                    {"type": "trade", "location": "central_market", "value": 9},
                    {"type": "service", "location": "bank", "value": 8},
                ]
            )
        else:
            opportunities.extend(
                [
                    {"type": "entertainment", "location": "cinema", "value": 6},
                    {"type": "entertainment", "location": "arcade", "value": 7},
                ]
            )
        if hour > 21 or hour < 6:
            opportunities.append({"type": "quiet_trespass", "location": "storage_room", "value": 10})
        return opportunities

    def _nearby_people(self, world_state: dict[str, Any]) -> list[dict[str, Any]]:
        current_zone = world_state.get("current_zone", "market_square")
        nearby: list[dict[str, Any]] = []
        for citizen in world_state.get("citizens", []):
            if citizen.get("location") == current_zone:
                nearby.append(citizen)
        return nearby

    def _nearby_buildings(self, world_state: dict[str, Any]) -> list[dict[str, Any]]:
        current_zone = world_state.get("current_zone", "market_square")
        nearby: list[dict[str, Any]] = []
        for building in world_state.get("buildings", []):
            if building.get("district") == current_zone or building.get("name") == current_zone:
                nearby.append(building)
        return nearby

    @staticmethod
    def _home_for(name: str) -> str:
        mapping = {
            "Ari": "ari_house",
            "Nora": "nora_house",
            "Sam": "sam_house",
            "Dain": "guard_barracks",
            "Lena": "riverside_flat",
            "Omar": "harbor_flat",
            "Mira": "artist_loft",
            "Tariq": "old_town_apartment",
            "Noah": "city_apartment",
            "Sana": "music_hall_suite",
            "Ivy": "student_dorm",
            "Rami": "garage_room",
        }
        return mapping.get(name, "city_home")

    @staticmethod
    def _income_for(role: str) -> str:
        if role in {"guard", "nurse", "teacher", "clerk"}:
            return "stable"
        if role in {"driver", "mechanic", "builder", "chef"}:
            return "working"
        if role in {"artist", "musician", "student"}:
            return "variable"
        return "mixed"

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, round(value, 3)))

