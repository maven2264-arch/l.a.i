"""Decision logic for LAI."""

from __future__ import annotations

from typing import Any

from LAI.planning.strategic_planner import StrategicPlanner
from LAI.decision.strategy_selector import StrategySelector


class DecisionEngine:
    """Selects an action from the current state, mission, and memory."""

    def __init__(self) -> None:
        self.strategy_selector = StrategySelector()
        self.planner = StrategicPlanner()

    def choose_action(
        self,
        state: dict[str, Any],
        mission: dict[str, Any],
        emotions: dict[str, float],
        memories: list[dict[str, Any]],
        learned_preferences: dict[str, float] | None = None,
        appraisal: dict[str, float] | None = None,
        body_state: dict[str, float] | None = None,
        social_model: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        strategy = self.strategy_selector.select(emotions, mission)
        candidates = self._build_candidates(state, mission, strategy, memories)
        learned_preferences = learned_preferences or {}
        appraisal = appraisal or {}
        body_state = body_state or {}
        social_model = social_model or {}
        plan = self.planner.build_plan(
            state,
            mission,
            candidates,
            body_state=body_state,
            social_model=social_model,
        )
        scored = [
            {
                "action": action,
                "score": self._score_action(
                    action,
                    state,
                    mission,
                    emotions,
                    memories,
                    learned_preferences,
                    appraisal,
                    body_state,
                    social_model,
                ),
            }
            for action in candidates
        ]
        best = max(scored, key=lambda item: item["score"])
        chosen = dict(best["action"])
        chosen["strategy"] = strategy
        chosen["score"] = round(best["score"], 3)
        chosen["plan"] = plan
        return chosen

    def _build_candidates(
        self,
        state: dict[str, Any],
        mission: dict[str, Any],
        strategy: str,
        memories: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        entities = state.get("entities", [])
        mission_name = mission.get("name", "unknown")
        environment = state.get("environment", "generic")
        candidates: list[dict[str, Any]] = [
            {"type": "explore", "mission": mission_name},
            {"type": "observe", "mission": mission_name},
        ]
        if state.get("time") == "night" and environment == "generic":
            candidates.append({"type": "go_home", "mission": mission_name})
        elif state.get("time") == "night":
            candidates.append({"type": "seek_shelter", "mission": mission_name})
        if entities:
            candidates.append({"type": "engage_enemy", "mission": mission_name, "target": entities[0]})
            candidates.append({"type": "retreat", "mission": mission_name, "target": entities[0]})
        if state.get("blocks"):
            candidates.append({"type": "collect_resource", "mission": mission_name})
        inventory = state.get("inventory", {})
        if isinstance(inventory, dict) and (inventory.get("wood", 0) > 0 or inventory.get("stone", 0) > 0):
            candidates.append({"type": "craft_plan", "mission": mission_name})
        if "eat" in state.get("activities", []):
            candidates.append({"type": "eat", "mission": mission_name})
        if "drink" in state.get("activities", []):
            candidates.append({"type": "drink", "mission": mission_name})
        if "work" in state.get("activities", []):
            candidates.append({"type": "work", "mission": mission_name})
        if "study" in state.get("activities", []):
            candidates.append({"type": "study", "mission": mission_name})
        if "visit_location" in state.get("activities", []):
            candidates.append({"type": "visit_location", "mission": mission_name})
        if "exercise" in state.get("activities", []):
            candidates.append({"type": "exercise", "mission": mission_name})
        if state.get("people"):
            candidates.append({"type": "socialize", "mission": mission_name, "target": state["people"][0]})
        if state.get("people"):
            candidates.append({"type": "help_person", "mission": mission_name, "target": state["people"][0]})
            candidates.append({"type": "trade", "mission": mission_name, "target": state["people"][0]})
            candidates.append({"type": "play", "mission": mission_name, "target": state["people"][0]})
        if state.get("law_system"):
            candidates.append({"type": "comply_with_law", "mission": mission_name})
            candidates.append({"type": "report_truth", "mission": mission_name})
            if state.get("legal_status", {}).get("wanted_level", 0.0) > 0.15:
                candidates.append({"type": "avoid_authority", "mission": mission_name})
                candidates.append({"type": "hide_activity", "mission": mission_name})
            if any(opportunity.get("type") == "quiet_trespass" for opportunity in state.get("opportunities", [])):
                candidates.append({"type": "trespass", "mission": mission_name})
            if state.get("economy_detail", {}).get("scarcity_index", 0.0) > 0.3:
                candidates.append({"type": "take_illegal_advantage", "mission": mission_name})
        if mission_name == "express_internal_state":
            candidates.append({"type": "speak", "mission": mission_name})
            candidates.append({"type": "state_opinion", "mission": mission_name})
            candidates.append({"type": "refuse", "mission": mission_name})
        if mission_name == "rest_and_dream":
            candidates.append({"type": "sleep", "mission": mission_name})
            candidates.append({"type": "dream", "mission": mission_name})
        if mission_name == "creative_thinking":
            candidates.append({"type": "generate_idea", "mission": mission_name})
            candidates.append({"type": "imagine", "mission": mission_name})
            candidates.append({"type": "ask_self", "mission": mission_name})
            candidates.append({"type": "study", "mission": mission_name})
        if mission_name in {"self_development", "research_deeper"}:
            candidates.append({"type": "study", "mission": mission_name})
            candidates.append({"type": "ask_self", "mission": mission_name})
            candidates.append({"type": "observe", "mission": mission_name})
            candidates.append({"type": "generate_idea", "mission": mission_name})
            candidates.append({"type": "refactor_code", "mission": mission_name})
            candidates.append({"type": "review_code", "mission": mission_name})
            candidates.append({"type": "open_url", "mission": mission_name, "target": "https://www.bing.com/search?q=coding+design+patterns"})
            candidates.append({"type": "open_app", "mission": mission_name, "target": "vscode"})
            candidates.append({"type": "search_web", "mission": mission_name, "query": "best software architecture and coding practices"})
        if mission_name == "seek_entertainment":
            candidates.append({"type": "entertain_self", "mission": mission_name})
            candidates.append({"type": "imagine", "mission": mission_name})
        if mission_name == "social_contact":
            candidates.append({"type": "ask_others", "mission": mission_name})
            candidates.append({"type": "argue", "mission": mission_name})
            candidates.append({"type": "state_opinion", "mission": mission_name})
        if mission_name == "build_community":
            candidates.append({"type": "help_person", "mission": mission_name})
            candidates.append({"type": "trade", "mission": mission_name})
            candidates.append({"type": "build_structure", "mission": mission_name})
        if mission_name == "daily_life":
            candidates.append({"type": "work", "mission": mission_name})
            candidates.append({"type": "study", "mission": mission_name})
            candidates.append({"type": "visit_location", "mission": mission_name})
        if mission_name == "self_care":
            candidates.append({"type": "eat", "mission": mission_name})
            candidates.append({"type": "drink", "mission": mission_name})
            candidates.append({"type": "exercise", "mission": mission_name})
        if mission_name == "civic_life":
            candidates.append({"type": "comply_with_law", "mission": mission_name})
            candidates.append({"type": "report_truth", "mission": mission_name})
            candidates.append({"type": "work", "mission": mission_name})
            candidates.append({"type": "trade", "mission": mission_name})
        if mission_name == "seek_advantage":
            candidates.append({"type": "hide_activity", "mission": mission_name})
            candidates.append({"type": "trespass", "mission": mission_name})
            candidates.append({"type": "take_illegal_advantage", "mission": mission_name})
        if memories:
            candidates.append({"type": "reuse_successful_pattern", "mission": mission_name})
            if any(float(memory.get("result", {}).get("reward", 0)) < 0 for memory in memories):
                candidates.append({"type": "lie", "mission": mission_name})
        candidate_types = {candidate["type"] for candidate in candidates}
        if strategy in {"survival", "defensive"} and "seek_shelter" not in candidate_types and "go_home" not in candidate_types:
            if environment == "generic":
                candidates.append({"type": "go_home", "mission": mission_name})
            else:
                candidates.append({"type": "seek_shelter", "mission": mission_name})
        return candidates

    def _score_action(
        self,
        action: dict[str, Any],
        state: dict[str, Any],
        mission: dict[str, Any],
        emotions: dict[str, float],
        memories: list[dict[str, Any]],
        learned_preferences: dict[str, float],
        appraisal: dict[str, float],
        body_state: dict[str, float],
        social_model: dict[str, Any],
    ) -> float:
        action_type = action["type"]
        threat = self._threat_level(state)
        mission_name = mission.get("name", "")
        mission_priority = float(mission.get("priority", 0)) / 10.0
        memory_bias = self._memory_bias(action_type, memories)
        anger = emotions.get("anger", 0.5)
        regret = emotions.get("regret", 0.5)
        curiosity = emotions.get("curiosity", 0.5)
        knowledge_thirst = emotions.get("knowledge_thirst", curiosity)
        confidence = emotions.get("confidence", 0.5)
        calm = emotions.get("calm", 0.5)
        focus = emotions.get("focus", 0.5)
        boredom = emotions.get("boredom", 0.5)
        loneliness = emotions.get("loneliness", 0.5)
        social_pull = min(1.0, len(state.get("people", [])) * 0.2)
        daily_needs = state.get("daily_needs", {})
        hunger = float(daily_needs.get("hunger", 0.4))
        thirst = float(daily_needs.get("thirst", 0.4))
        comfort = float(daily_needs.get("comfort", 0.6))
        pain = float(body_state.get("pain", 0.1))
        strain = float(body_state.get("strain", 0.2))
        novelty = float(appraisal.get("novelty", 0.0))
        control = float(appraisal.get("control", 0.5))
        social_meaning = float(appraisal.get("social_meaning", 0.0))
        loss_gain = float(appraisal.get("loss_gain", 0.0))
        norm_pressure = float(social_model.get("norm_pressure", 0.0))
        legal_status = state.get("legal_status", {})
        wanted_level = float(legal_status.get("wanted_level", 0.0))
        legal_risk = state.get("legal_risk", {})
        detection_risk = float(legal_risk.get("detection_risk", 0.0))
        boredom_signal = float((state.get("memory_recognition") or {}).get("boredom_signal", 0.0))

        score = 0.0
        mission_alignment = {
            "self_care": {"eat", "drink", "exercise", "sleep", "dream"},
            "daily_life": {"work", "study", "visit_location", "socialize"},
            "explore_area": {"explore", "observe", "visit_location", "craft_plan", "reuse_successful_pattern"},
            "creative_thinking": {"generate_idea", "imagine", "ask_self"},
            "social_contact": {"ask_others", "state_opinion", "socialize", "help_person"},
            "build_community": {"help_person", "trade", "build_structure"},
            "survive_night": {"seek_shelter", "go_home", "retreat", "observe"},
            "collect_resources": {"collect_resource", "craft_plan"},
            "civic_life": {"comply_with_law", "report_truth", "work", "trade"},
        }
        if action_type == "engage_enemy":
            score += threat * 0.9 + anger * 0.8 + confidence * 0.4 - regret * 0.5 + control * 0.2
            if mission_name == "defend_base":
                score += 0.5
        elif action_type == "go_home":
            score += 0.55 + threat * 0.2 + calm * 0.2 + comfort * 0.2 + mission_priority * 0.2
            if state.get("time") == "night":
                score += 0.4
        elif action_type == "retreat":
            score += threat * 0.8 + regret * 0.7 + calm * 0.2 - confidence * 0.2 + pain * 0.3 + strain * 0.2
            if mission_name == "survive_night":
                score += 0.5
        elif action_type == "seek_shelter":
            score += threat * 0.7 + focus * 0.3 + calm * 0.2
            if state.get("time") == "night":
                score += 0.6
        elif action_type == "collect_resource":
            score += curiosity * 0.4 + confidence * 0.2 + mission_priority * 0.4 + novelty * 0.2
            if mission_name == "collect_resources":
                score += 0.7
        elif action_type == "reuse_successful_pattern":
            score += memory_bias * 0.9 + focus * 0.3 + confidence * 0.2
        elif action_type == "craft_plan":
            score += focus * 0.5 + calm * 0.4 + mission_priority * 0.2
        elif action_type == "speak":
            score += mission_priority * 0.5 + anger * 0.2 + curiosity * 0.2 + calm * 0.1
        elif action_type == "sleep":
            score += (1.0 - confidence) * 0.1 + mission_priority * 0.7 + regret * 0.1 + calm * 0.2
        elif action_type == "dream":
            score += mission_priority * 0.6 + focus * 0.2 + calm * 0.3
        elif action_type == "generate_idea":
            score += curiosity * 0.35 + focus * 0.35 + calm * 0.2 + knowledge_thirst * 0.15 + mission_priority * 0.3 + boredom * 0.25
        elif action_type == "imagine":
            score += curiosity * 0.35 + calm * 0.2 + focus * 0.2 + mission_priority * 0.3 + boredom * 0.2
        elif action_type == "ask_self":
            score += regret * 0.2 + focus * 0.3 + mission_priority * 0.2
        elif action_type == "ask_others":
            score += calm * 0.2 + curiosity * 0.2 + mission_priority * 0.4 + social_meaning * 0.25 + loneliness * 0.2
        elif action_type == "argue":
            score += anger * 0.3 + confidence * 0.3 + mission_priority * 0.3
        elif action_type == "state_opinion":
            score += confidence * 0.3 + calm * 0.2 + mission_priority * 0.4
        elif action_type == "refuse":
            score += regret * 0.2 + calm * 0.2 + mission_priority * 0.3
        elif action_type == "lie":
            score += regret * 0.2 + confidence * 0.1 + mission_priority * 0.2 - norm_pressure * 0.2
        elif action_type == "entertain_self":
            score += curiosity * 0.25 + confidence * 0.2 + mission_priority * 0.5 + novelty * 0.25 + boredom * 0.3
        elif action_type == "help_person":
            score += (
                calm * 0.2
                + confidence * 0.2
                + social_pull * 0.5
                + mission_priority * 0.3
                + social_meaning * 0.25
                + loneliness * 0.2
            )
        elif action_type == "trade":
            score += confidence * 0.2 + focus * 0.2 + social_pull * 0.4 + mission_priority * 0.3
        elif action_type == "build_structure":
            score += focus * 0.3 + calm * 0.2 + mission_priority * 0.4
        elif action_type == "play":
            score += curiosity * 0.2 + calm * 0.2 + social_pull * 0.4 + mission_priority * 0.3 + novelty * 0.15
        elif action_type == "eat":
            score += hunger * 0.7 + mission_priority * 0.3 + pain * 0.1 + strain * 0.1
        elif action_type == "drink":
            score += thirst * 0.7 + mission_priority * 0.3 + strain * 0.1
        elif action_type == "work":
            score += focus * 0.3 + confidence * 0.2 + mission_priority * 0.4
        elif action_type == "study":
            score += focus * 0.4 + curiosity * 0.25 + knowledge_thirst * 0.22 + mission_priority * 0.3
            if mission_name in {"self_development", "research_deeper"}:
                score += 0.35 + knowledge_thirst * 0.2
        elif action_type == "refactor_code":
            score += focus * 0.38 + knowledge_thirst * 0.3 + mission_priority * 0.48 + confidence * 0.15
            if mission_name in {"self_development", "research_deeper"}:
                score += 0.4 + novelty * 0.15
        elif action_type == "review_code":
            score += focus * 0.35 + curiosity * 0.25 + mission_priority * 0.42 + confidence * 0.22 + knowledge_thirst * 0.15
            if mission_name in {"self_development", "research_deeper"}:
                score += 0.35 + focus * 0.1
        elif action_type in {"open_app", "open_url", "open_browser"}:
            score += mission_priority * 0.48 + curiosity * 0.18 + confidence * 0.12 + knowledge_thirst * 0.15
            if mission_name in {"self_development", "research_deeper"}:
                score += 0.25 + knowledge_thirst * 0.1
        elif action_type == "search_web":
            score += mission_priority * 0.52 + knowledge_thirst * 0.3 + curiosity * 0.22
            if mission_name in {"self_development", "research_deeper"}:
                score += 0.35 + curiosity * 0.12
        elif action_type == "visit_location":
            score += curiosity * 0.2 + comfort * 0.2 + mission_priority * 0.4 + novelty * 0.2
        elif action_type == "socialize":
            score += social_pull * 0.5 + calm * 0.2 + mission_priority * 0.3 + social_meaning * 0.25 + loneliness * 0.2
        elif action_type == "exercise":
            score += comfort * 0.1 + confidence * 0.2 + mission_priority * 0.3 - pain * 0.1
        elif action_type == "comply_with_law":
            score += norm_pressure * 0.4 + calm * 0.2 + mission_priority * 0.3 + wanted_level * 0.3
        elif action_type == "report_truth":
            score += norm_pressure * 0.35 + confidence * 0.15 + mission_priority * 0.25 + social_meaning * 0.15
        elif action_type == "avoid_authority":
            score += wanted_level * 0.55 + regret * 0.2 + threat * 0.2
        elif action_type == "hide_activity":
            score += wanted_level * 0.4 + confidence * 0.1 + mission_priority * 0.25 - norm_pressure * 0.15
        elif action_type == "trespass":
            score += control * 0.2 + novelty * 0.15 + mission_priority * 0.25 - detection_risk * 0.45 + loss_gain * 0.25
        elif action_type == "take_illegal_advantage":
            score += control * 0.2 + mission_priority * 0.2 + loss_gain * 0.35 - detection_risk * 0.5 - norm_pressure * 0.15
        elif action_type == "observe":
            score += calm * 0.4 + curiosity * 0.3 + regret * 0.2
        elif action_type == "explore":
            score += curiosity * 0.6 + confidence * 0.2 + mission_priority * 0.2 + novelty * 0.25 + loss_gain * 0.1

        aligned = True
        if mission_name in mission_alignment:
            if action_type in mission_alignment[mission_name]:
                score += 0.45
            else:
                score -= 0.7
                aligned = False
        
        # Intrinsic motivation bonuses for self-improvement and knowledge-seeking
        if mission_name == "self_development":
            if action_type in {"study", "refactor_code", "review_code", "generate_idea", "ask_self"}:
                score += 0.5 + knowledge_thirst * 0.25 + focus * 0.1
            if action_type in {"open_url", "search_web", "open_app"}:
                score += 0.3 + knowledge_thirst * 0.15
        
        if mission_name == "research_deeper":
            if action_type in {"study", "search_web", "open_url", "ask_self", "generate_idea"}:
                score += 0.45 + curiosity * 0.2 + knowledge_thirst * 0.2
        
        # Knowledge-seeking rewards intrinsic motivation boost
        if knowledge_thirst > 0.7 and action_type in {"study", "search_web", "refactor_code", "ask_self"}:
            score += 0.25 + (knowledge_thirst - 0.7) * 0.4
        
        # Self-development always gets an intrinsic boost when thirst is high
        if knowledge_thirst > 0.65 and action_type in {"open_app", "open_browser"}:
            score += 0.15

        preference_weight = 0.8 if aligned else 0.08
        memory_weight = 1.0 if aligned else 0.1
        learned_bonus = learned_preferences.get(action_type, 0.0) * preference_weight
        repetition_penalty = self._repetition_penalty(action_type, memories)
        boredom_escape_bonus = 0.0
        if boredom_signal > 0.68 and action_type in {"imagine", "generate_idea", "visit_location", "play", "socialize"}:
            boredom_escape_bonus = 0.25
        cognitive_bonus = self._cognitive_bonus(
            action_type,
            emotions,
            appraisal,
            body_state,
            social_model,
            mission_name,
            memory_bias,
            boredom_signal,
        )
        return score + (memory_bias * memory_weight) + learned_bonus + boredom_escape_bonus + cognitive_bonus - repetition_penalty

    def _cognitive_bonus(
        self,
        action_type: str,
        emotions: dict[str, float],
        appraisal: dict[str, float],
        body_state: dict[str, float],
        social_model: dict[str, Any],
        mission_name: str,
        memory_bias: float,
        boredom_signal: float,
    ) -> float:
        curiosity = emotions.get("curiosity", 0.5)
        knowledge_thirst = emotions.get("knowledge_thirst", curiosity)
        focus = emotions.get("focus", 0.5)
        confidence = emotions.get("confidence", 0.5)
        novelty = float(appraisal.get("novelty", 0.0))
        memory_depth = min(1.0, len(body_state.get("history", [])) / 8.0) if isinstance(body_state.get("history"), list) else 0.0
        mission_intellect = 0.25 if mission_name in {"creative_thinking", "research_deeper", "explore_area"} else 0.0
        intelligence = (
            curiosity * 0.3
            + knowledge_thirst * 0.2
            + focus * 0.2
            + confidence * 0.12
            + novelty * 0.12
            + memory_bias * 0.05
            + mission_intellect * 0.25
        )
        if action_type in {"craft_plan", "study", "generate_idea", "imagine", "ask_self", "ask_others", "reuse_successful_pattern", "observe", "explore", "work", "refactor_code", "review_code"}:
            return min(0.42, intelligence * 0.2 + (knowledge_thirst * 0.1) + (boredom_signal * 0.1))
        if action_type in {"help_person", "socialize", "state_opinion"}:
            return min(0.18, curiosity * 0.12 + float(social_model.get("norm_pressure", 0.0)) * 0.08)
        if action_type == "craft_plan":
            return min(0.45, intelligence * 0.24 + focus * 0.08)
        return min(0.12, intelligence * 0.12)

    def _threat_level(self, state: dict[str, Any]) -> float:
        entities = state.get("entities", [])
        if not entities:
            return 0.0
        aggregate = 0.0
        for entity in entities:
            distance = float(entity.get("distance", 10))
            entity_threat = float(entity.get("threat", 0.5))
            aggregate += entity_threat + max(0.0, (10.0 - distance) / 20.0)
        return min(1.0, aggregate / max(1, len(entities)))

    def _memory_bias(self, action_type: str, memories: list[dict[str, Any]]) -> float:
        if not memories:
            return 0.0
        score = 0.0
        for memory in memories:
            if memory.get("action", {}).get("type") != action_type:
                continue
            reward = float(memory.get("result", {}).get("reward", 0))
            score += reward / 10.0
        return max(-0.5, min(0.8, score))

    def _repetition_penalty(self, action_type: str, memories: list[dict[str, Any]]) -> float:
        if not memories:
            return 0.0
        last_actions = [memory.get("action", {}).get("type", "") for memory in memories[:6]]
        repeats = sum(1 for item in last_actions if item == action_type)
        if repeats <= 2:
            return 0.0
        return min(0.75, (repeats - 2) * 0.22)
