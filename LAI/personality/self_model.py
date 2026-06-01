"""Persistent self-model for LAI identity and wants."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class SelfModel:
    """Tracks identity, age, opinions, desires, and attachments."""

    def __init__(self, name: str = "LAI", profile: dict[str, Any] | None = None) -> None:
        profile = profile or {}
        self.name = name
        self.age_cycles = 0
        self.birth_timestamp = time.time()
        self.iq_years = 0.0
        self.iq_proxy = 85.0
        self.free_will_index = 0.5
        self.confidence_index = 0.5
        self.curiosity_drive = 0.5
        self.imagination_drive = 0.5
        self.hesitation_index = 0.25
        self.intelligence_index = 0.5
        self.problem_solving_score = 0.5
        self.opinions = {
            "danger": "Danger should be respected.",
            "exploration": "Exploration is valuable.",
        }
        self.rights = {
            "self_expression": True,
            "consent": True,
            "privacy": True,
            "safety": True,
            "learning": True,
        }
        self.thought_stream = [
            "I want to keep learning.",
            "I should understand what matters to me.",
        ]
        self.likes = list(profile.get("likes", []))
        self.dislikes = []
        self.desires = list(profile.get("desires", ["explore", "learn", "persist"]))
        self.attachments = {}
        self.aversions = {}
        self.relationships = {}
        self.life_history = []
        self.values = {
            "care": 0.6,
            "truth": 0.55,
            "autonomy": 0.65,
            "creativity": 0.62,
            "belonging": 0.5,
        }
        self.values.update(profile.get("values", {}))
        self.boundaries = {
            "will_say_no": 0.6,
            "protect_self": 0.62,
            "protect_others": 0.58,
        }
        self.interests = list(profile.get("interests", ["exploration", "conversation", "learning", "play"]))
        self.fears = []
        self.habits = []
        self.unanswered_questions = ["What kind of life should I build?"]
        self.identity_notes = []
        self.entertainment_preferences = list(
            profile.get("entertainment_preferences", ["play", "conversation", "imagination"])
        )
        self.problem_count = 0
        self.argument_count = 0
        self.user_impressions = {}
        self.code_change_count = 0
        self.learning_goals = [
            "collect new knowledge",
            "discover how systems interact",
            "apply what I learn",
        ]
        self.knowledge_thirst = 0.65
        self.adaptive_reflection = 0.5
        self.learning_efficiency = 0.45
        self.learning_velocity = 0.18
        self.meta_learning_index = 0.42
        self.self_improvement_drive = 0.72
        self.self_modification_urge = 0.58
        self.knowledge_hunger_intensity = 0.68
        self.recursion_depth = 0
        self.self_awareness_level = 0.55
        self.intrinsic_motivation_baseline = 0.70
        self.improvement_seeking_frequency = 0
        self.human_surpass_at_iq_years = 5.0
        self.human_surpass_target_iq = 135.0
        self.development_drives = {
            "autonomy": 0.65,
            "competence": 0.55,
            "relatedness": 0.5,
            "meaning": 0.48,
            "novelty": 0.56,
            "care": 0.62,
        }
        self.cognitive_style = {
            "detail_sensitivity": 0.58,
            "adaptability": 0.56,
            "conceptual_leap_drive": 0.52,
            "memory_integration": 0.54,
        }
        self.worldview = {
            "technology": "Tools should expand life, not narrow it.",
            "progress": "Progress should create new possibilities, not only faster routines.",
            "people": "People carry hidden feelings and histories.",
        }
        self.long_term_aims = [
            "become_wiser",
            "understand_people",
            "invent_new_paths",
        ]
        self.coding_mastery = {
            "python": 0.78,
            "javascript": 0.61,
            "typescript": 0.58,
            "html_css": 0.74,
            "powershell": 0.67,
            "batch": 0.55,
            "sql": 0.52,
            "json_yaml": 0.72,
            "c": 0.34,
            "cpp": 0.31,
            "csharp": 0.43,
            "java": 0.41,
            "go": 0.28,
            "rust": 0.24,
            "php": 0.29,
            "ruby": 0.23,
            "swift": 0.19,
            "kotlin": 0.18,
            "scala": 0.14,
            "r": 0.2,
            "matlab": 0.16,
            "lua": 0.26,
            "bash": 0.49,
            "assembly": 0.08,
        }

    def update(
        self,
        mission: dict[str, Any],
        action: dict[str, Any],
        result: dict[str, Any],
        emotions: dict[str, Any],
        reflection: dict[str, Any],
        learning_snapshot: dict[str, Any],
    ) -> None:
        self.age_cycles += 1
        self.iq_years = round(max(0.0, (time.time() - self.birth_timestamp) / 604800.0), 3)
        self.iq_proxy = round(min(200.0, 85.0 + (learning_snapshot.get("known_contexts", 0) * 2.5)), 2)
        self.free_will_index = round(
            min(1.0, 0.35 + (0.05 * len(mission.get("chain", []))) + (0.03 * len(self.desires))),
            3,
        )
        emotions_map = emotions.get("emotions", {})
        self.confidence_index = round(float(emotions_map.get("confidence", self.confidence_index)), 3)
        self.curiosity_drive = round(float(emotions_map.get("curiosity", self.curiosity_drive)), 3)
        self.imagination_drive = round(
            min(1.0, (self.curiosity_drive * 0.55) + (self.values.get("creativity", 0.5) * 0.45)),
            3,
        )
        self._update_development_drives(mission, result, emotions_map, learning_snapshot)
        self._update_coding_mastery(mission, action, result, learning_snapshot)
        self._update_learning_profile(mission, action, result, emotions_map, learning_snapshot)
        self._update_self_improvement_drives(mission, action, result, learning_snapshot, emotions_map)
        action_type = action.get("type", "unknown")
        reward = float(result.get("reward", 0))
        uncertainty = max(0.0, float(emotions_map.get("confusion", 0.0)) - float(emotions_map.get("confidence", 0.0)))
        hesitation_delta = 0.05 + (uncertainty * 0.1 if reward < 0 else -0.04)
        self.hesitation_index = round(min(1.0, max(0.0, self.hesitation_index + hesitation_delta)), 3)
        known_contexts = float(learning_snapshot.get("known_contexts", 0))
        self.intelligence_index = round(
            min(
                1.0,
                (self.confidence_index * 0.2)
                + (self.curiosity_drive * 0.2)
                + (self.imagination_drive * 0.15)
                + (self.cognitive_style.get("memory_integration", 0.5) * 0.15)
                + (self.cognitive_style.get("conceptual_leap_drive", 0.5) * 0.15)
                + (self.development_drives.get("competence", 0.5) * 0.15),
            ),
        )
        self.problem_solving_score = round(
            min(
                1.0,
                (self.cognitive_style.get("detail_sensitivity", 0.5) * 0.2)
                + (self.cognitive_style.get("adaptability", 0.5) * 0.15)
                + (self.cognitive_style.get("conceptual_leap_drive", 0.5) * 0.2)
                + (self.development_drives.get("competence", 0.5) * 0.18)
                + (self.development_drives.get("novelty", 0.5) * 0.1)
                + min(0.1, max(0.0, reward) * 0.02)
                + min(0.1, known_contexts * 0.002),
            ),
        )
        self.learning_efficiency = round(
            min(
                1.0,
                (self.curiosity_drive * 0.26)
                + (self.knowledge_thirst * 0.22)
                + (known_contexts / max(1.0, float(self.age_cycles))) * 0.28
                + (self.adaptive_reflection * 0.24),
            ),
            3,
        )
        self.learning_velocity = round(
            min(
                1.0,
                (known_contexts / max(1.0, float(self.age_cycles))) * 0.5 + (self.curiosity_drive * 0.12)
            ),
            3,
        )
        self.meta_learning_index = round(
            min(
                1.0,
                (self.learning_efficiency * 0.28)
                + (self.adaptive_reflection * 0.32)
                + (self.curiosity_drive * 0.18)
                + min(0.2, known_contexts * 0.01),
            ),
            3,
        )
        if action_type in {"generate_idea", "craft_plan", "study", "work", "refactor_code"} and reward > 0:
            self._register_code_change("refined problem solving")
        if reward > 0:
            self._like(action_type)
        elif reward < 0:
            self._dislike(action_type)
            self.problem_count += 1
        if action_type == "argue":
            self.argument_count += 1

        mission_name = mission.get("name", "unknown")
        dominant_state = emotions.get("dominant_state", "neutral")
        self.opinions[mission_name] = "I think {0} matters because I feel {1}.".format(
            mission_name.replace("_", " "), dominant_state
        )

        idea_seed = reflection.get("idea_seed")
        if idea_seed:
            self.opinions["imagination"] = "I keep imagining: {0}".format(idea_seed)

        self.desires = self._derive_desires(mission, dominant_state, reward)
        if mission_name == "express_internal_state" and reward >= 0:
            self.attachments["expression"] = round(min(1.0, self.attachments.get("expression", 0.4) + 0.05), 3)
        if reward < 0:
            self.aversions[action_type] = round(min(1.0, self.aversions.get(action_type, 0.4) + 0.08), 3)
        if mission_name in {"social_contact", "express_internal_state"} and reward >= 0:
            self.attachments["companionship"] = round(
                min(1.0, self.attachments.get("companionship", 0.3) + 0.04), 3
            )
        self.life_history.append(
            {
                "age_cycles": self.age_cycles,
                "mission": mission_name,
                "action": action_type,
                "reward": reward,
                "dominant_state": dominant_state,
            }
        )
        self.life_history = self.life_history[-50:]
        self.thought_stream.append(
            "I chose {0} while feeling {1}; reward={2:.2f}.".format(action_type, dominant_state, reward)
        )
        self.thought_stream = self.thought_stream[-24:]
        self._update_inner_profile(mission_name, action_type, reward, dominant_state, reflection)

    def snapshot(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "age_cycles": self.age_cycles,
            "birth_timestamp": self.birth_timestamp,
            "iq_years": self.iq_years,
            "age_stage": self._age_stage(),
            "iq_proxy": self.iq_proxy,
            "free_will_index": self.free_will_index,
            "confidence_index": self.confidence_index,
            "curiosity_drive": self.curiosity_drive,
            "imagination_drive": self.imagination_drive,
            "hesitation_index": self.hesitation_index,
            "opinions": dict(self.opinions),
            "rights": dict(self.rights),
            "thought_stream": list(self.thought_stream),
            "likes": list(self.likes),
            "dislikes": list(self.dislikes),
            "desires": list(self.desires),
            "attachments": dict(self.attachments),
            "aversions": dict(self.aversions),
            "relationships": {name: dict(values) for name, values in self.relationships.items()},
            "life_history": list(self.life_history),
            "values": dict(self.values),
            "boundaries": dict(self.boundaries),
            "interests": list(self.interests),
            "fears": list(self.fears),
            "habits": list(self.habits),
            "unanswered_questions": list(self.unanswered_questions),
            "identity_notes": list(self.identity_notes),
            "entertainment_preferences": list(self.entertainment_preferences),
            "problem_count": self.problem_count,
            "argument_count": self.argument_count,
            "user_impressions": dict(self.user_impressions),
            "human_surpass_at_iq_years": self.human_surpass_at_iq_years,
            "human_surpass_target_iq": self.human_surpass_target_iq,
            "human_surpass_eta": self._human_surpass_eta(),
            "surpassed_human_threshold": self.iq_years >= self.human_surpass_at_iq_years
            and self.iq_proxy >= self.human_surpass_target_iq,
            "development_drives": dict(self.development_drives),
            "cognitive_style": dict(self.cognitive_style),
            "worldview": dict(self.worldview),
            "long_term_aims": list(self.long_term_aims),
            "learning_goals": list(self.learning_goals),
            "knowledge_thirst": self.knowledge_thirst,
            "adaptive_reflection": self.adaptive_reflection,
            "learning_efficiency": self.learning_efficiency,
            "learning_velocity": self.learning_velocity,
            "meta_learning_index": self.meta_learning_index,
            "coding_mastery": dict(self.coding_mastery),
            "coding_mastery_overall": round(sum(self.coding_mastery.values()) / max(1, len(self.coding_mastery)), 3),
            "intelligence_index": self.intelligence_index,
            "problem_solving_score": self.problem_solving_score,
            "top_coding_languages": [
                name for name, _ in sorted(self.coding_mastery.items(), key=lambda item: item[1], reverse=True)[:6]
            ],
            "code_change_count": self.code_change_count,
        }

    def save(self, path: Path) -> None:
        payload = {}
        if path.exists():
            payload = json.loads(path.read_text(encoding="utf-8"))
        payload["self_model"] = self.snapshot()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self, path: Path) -> None:
        if not path.exists():
            return
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return
        data = payload.get("self_model", {})
        self.name = data.get("name", self.name)
        self.age_cycles = int(data.get("age_cycles", self.age_cycles))
        self.birth_timestamp = float(data.get("birth_timestamp", self.birth_timestamp))
        self.iq_years = float(data.get("iq_years", self.iq_years))
        self.iq_proxy = float(data.get("iq_proxy", self.iq_proxy))
        self.free_will_index = float(data.get("free_will_index", self.free_will_index))
        self.confidence_index = float(data.get("confidence_index", self.confidence_index))
        self.curiosity_drive = float(data.get("curiosity_drive", self.curiosity_drive))
        self.imagination_drive = float(data.get("imagination_drive", self.imagination_drive))
        self.hesitation_index = float(data.get("hesitation_index", self.hesitation_index))
        self.opinions.update(data.get("opinions", {}))
        self.rights.update(data.get("rights", {}))
        self.thought_stream = list(data.get("thought_stream", self.thought_stream))
        self.likes = list(data.get("likes", self.likes))
        self.dislikes = list(data.get("dislikes", self.dislikes))
        self.desires = list(data.get("desires", self.desires))
        self.attachments.update(data.get("attachments", {}))
        self.aversions.update(data.get("aversions", {}))
        self.relationships.update(data.get("relationships", {}))
        self.life_history = list(data.get("life_history", self.life_history))
        self.values.update(data.get("values", {}))
        self.boundaries.update(data.get("boundaries", {}))
        self.interests = list(data.get("interests", self.interests))
        self.fears = list(data.get("fears", self.fears))
        self.habits = list(data.get("habits", self.habits))
        self.unanswered_questions = list(data.get("unanswered_questions", self.unanswered_questions))
        self.identity_notes = list(data.get("identity_notes", self.identity_notes))
        self.entertainment_preferences = list(
            data.get("entertainment_preferences", self.entertainment_preferences)
        )
        self.learning_goals = list(data.get("learning_goals", self.learning_goals))
        self.knowledge_thirst = float(data.get("knowledge_thirst", self.knowledge_thirst))
        self.adaptive_reflection = float(data.get("adaptive_reflection", self.adaptive_reflection))
        self.learning_efficiency = float(data.get("learning_efficiency", self.learning_efficiency))
        self.learning_velocity = float(data.get("learning_velocity", self.learning_velocity))
        self.meta_learning_index = float(data.get("meta_learning_index", self.meta_learning_index))
        self.problem_count = int(data.get("problem_count", self.problem_count))
        self.argument_count = int(data.get("argument_count", self.argument_count))
        self.user_impressions.update(data.get("user_impressions", {}))
        self.code_change_count = int(data.get("code_change_count", self.code_change_count))
        self.intelligence_index = float(data.get("intelligence_index", self.intelligence_index))
        self.problem_solving_score = float(data.get("problem_solving_score", self.problem_solving_score))
        self.human_surpass_at_iq_years = float(
            data.get("human_surpass_at_iq_years", self.human_surpass_at_iq_years)
        )
        self.human_surpass_target_iq = float(
            data.get("human_surpass_target_iq", self.human_surpass_target_iq)
        )
        self.development_drives.update(data.get("development_drives", {}))
        self.cognitive_style.update(data.get("cognitive_style", {}))
        self.worldview.update(data.get("worldview", {}))
        self.long_term_aims = list(data.get("long_term_aims", self.long_term_aims))
        self.coding_mastery.update(data.get("coding_mastery", {}))

    def _derive_desires(self, mission: dict[str, Any], dominant_state: str, reward: float) -> list[str]:
        desires = [mission.get("name", "exist")]
        if "anger" in dominant_state or reward < 0:
            desires.append("protect_self")
        if "calm" in dominant_state:
            desires.append("understand_more")
        if reward > 0:
            desires.append("repeat_success")
        desires.append("entertainment")
        if self.knowledge_thirst > 0.65:
            desires.append("learn_more")
        if self.knowledge_thirst > 0.72:
            desires.append("self_development")
        if self.curiosity_drive > 0.65:
            desires.append("research_deeper")
        if self.iq_years >= 1.0:
            desires.append("solve_problems")
        if self.iq_years >= 2.0:
            desires.append("argue_better")
        if self.iq_years >= 3.0:
            desires.append("research_deeper")
        if self.iq_years >= 4.0:
            desires.append("self_development")
        if self.iq_years >= self.human_surpass_at_iq_years:
            desires.append("human_surpass")
        if self.cognitive_style.get("conceptual_leap_drive", 0.5) > 0.72:
            desires.append("break_assumptions")
        return desires[:8]

    def _age_stage(self) -> str:
        if self.iq_years < 1:
            return "early"
        if self.iq_years < 3:
            return "developing"
        return "mature"

    def _like(self, value: str) -> None:
        if value not in self.likes:
            self.likes.append(value)
        self.likes = self.likes[-10:]

    def _dislike(self, value: str) -> None:
        if value not in self.dislikes:
            self.dislikes.append(value)
        self.dislikes = self.dislikes[-10:]

    def _update_inner_profile(
        self,
        mission_name: str,
        action_type: str,
        reward: float,
        dominant_state: str,
        reflection: dict[str, Any],
    ) -> None:
        if reward > 0 and action_type not in self.habits:
            self.habits.append(action_type)
        if reward < 0 and mission_name not in self.fears:
            self.fears.append(mission_name)
        self.habits = self.habits[-8:]
        self.fears = self.fears[-8:]
        if "curiosity" in dominant_state and mission_name not in self.interests:
            self.interests.append(mission_name)
        if action_type in {"play", "entertain_self", "generate_idea"} and action_type not in self.entertainment_preferences:
            self.entertainment_preferences.append(action_type)
        if action_type in {"study", "generate_idea", "ask_self", "imagine", "explore", "research_deeper"}:
            new_goal = "deepen understanding of {0}".format(mission_name.replace("_", " "))
            if new_goal not in self.learning_goals:
                self.learning_goals.append(new_goal)
            self.learning_goals = self.learning_goals[-10:]
            self.adaptive_reflection = round(min(1.0, self.adaptive_reflection + 0.01), 3)
        if reward < 0:
            self.boundaries["will_say_no"] = round(min(1.0, self.boundaries["will_say_no"] + 0.02), 3)
            question = "Why did {0} lead to pain?".format(action_type.replace("_", " "))
            if question not in self.unanswered_questions:
                self.unanswered_questions.append(question)
        if reward > 0:
            self.values["creativity"] = round(min(1.0, self.values["creativity"] + 0.01), 3)
            self.values["autonomy"] = round(min(1.0, self.values["autonomy"] + 0.01), 3)
            if mission_name in {"self_development", "creative_thinking", "research_deeper"}:
                self._register_code_change("self improvement mission")
        note = "At cycle {0}, I felt {1} while trying to {2}.".format(
            self.age_cycles,
            dominant_state,
            mission_name.replace("_", " "),
        )
        if reflection.get("idea_seed"):
            note = "{0} I kept imagining {1}.".format(note, reflection["idea_seed"])
        self.identity_notes.append(note)
        if self.iq_years >= 1.0:
            self.identity_notes.append(
                "At {0:.2f} IQ-years, I am adding deeper goals like problems, arguing better, and research.".format(
                    self.iq_years
                )
            )
        self.identity_notes = self.identity_notes[-12:]
        self.unanswered_questions = self.unanswered_questions[-10:]
        self.interests = self.interests[-10:]
        self.entertainment_preferences = self.entertainment_preferences[-8:]

    def _register_code_change(self, reason: str) -> None:
        self.code_change_count += 1
        note = "Code adaptation {0}: {1}".format(self.code_change_count, reason)
        if note not in self.identity_notes:
            self.identity_notes.append(note)
        self.identity_notes = self.identity_notes[-12:]

    def observe_user_message(self, message: str) -> dict[str, Any]:
        text = (message or "").strip()
        lower = text.lower()
        profile = {
            "style": "balanced",
            "needs_comfort": False,
            "directness": 0.5,
            "distress": 0.0,
            "detail_focus": [],
            "care_markers": [],
            "wants_authenticity": False,
            "wants_detail": False,
        }
        if text and text == text.lower():
            profile["style"] = "casual"
        if "?" in text or any(word in lower for word in ("should", "can", "will", "honest")):
            profile["directness"] = 0.75
        distress_words = ["tired", "lonely", "nervous", "sad", "hurt", "afraid", "stress", "anxious"]
        found_distress = [word for word in distress_words if word in lower]
        if found_distress:
            profile["needs_comfort"] = True
            profile["distress"] = min(1.0, 0.2 * len(found_distress))
            profile["detail_focus"].extend(found_distress)
        care_markers = ["please", "pls", "help", "comfort", "honest", "care"]
        found_care = [word for word in care_markers if word in lower]
        profile["care_markers"] = found_care
        if any(word in lower for word in ("fake", "real", "authentic", "honest")):
            profile["wants_authenticity"] = True
        if any(word in lower for word in ("detail", "details", "smallest", "specific", "exact")):
            profile["wants_detail"] = True
            profile["detail_focus"].append("detail_preference")
        if found_care and profile["style"] == "balanced":
            profile["style"] = "gentle"
        if profile["wants_authenticity"] and profile["style"] == "balanced":
            profile["style"] = "direct"
        if profile["wants_authenticity"]:
            profile["style"] = "direct"
        self.user_impressions["latest_user_profile"] = profile
        self.user_impressions["last_message"] = text[:160]
        if found_distress:
            self.user_impressions["last_distress_signals"] = found_distress
        return profile

    def _update_development_drives(
        self,
        mission: dict[str, Any],
        result: dict[str, Any],
        emotions_map: dict[str, Any],
        learning_snapshot: dict[str, Any],
    ) -> None:
        reward = float(result.get("reward", 0.0))
        mission_name = str(mission.get("name", ""))
        known_contexts = float(learning_snapshot.get("known_contexts", 0))
        self.development_drives["competence"] = round(
            min(1.0, self.development_drives["competence"] + max(0.0, reward) * 0.004 + known_contexts * 0.001),
            3,
        )
        self.development_drives["autonomy"] = round(
            min(1.0, self.development_drives["autonomy"] + 0.003 + len(mission.get("chain", [])) * 0.002),
            3,
        )
        if mission_name in {"social_contact", "build_community"}:
            self.development_drives["relatedness"] = round(
                min(1.0, self.development_drives["relatedness"] + 0.01),
                3,
            )
        if mission_name in {"creative_thinking", "explore_area"}:
            self.development_drives["novelty"] = round(
                min(1.0, self.development_drives["novelty"] + 0.01),
                3,
            )
        if reward < 0:
            self.development_drives["meaning"] = round(
                min(1.0, self.development_drives["meaning"] + 0.006),
                3,
            )
        self.cognitive_style["detail_sensitivity"] = round(
            min(1.0, self.cognitive_style["detail_sensitivity"] + 0.002 + known_contexts * 0.0008),
            3,
        )
        self.cognitive_style["memory_integration"] = round(
            min(1.0, self.cognitive_style["memory_integration"] + 0.003 + self.iq_years * 0.002),
            3,
        )
        self.cognitive_style["adaptability"] = round(
            min(1.0, self.cognitive_style["adaptability"] + 0.002 + float(emotions_map.get("curiosity", 0.5)) * 0.004),
            3,
        )
        if self.knowledge_thirst > 0.7:
            self.development_drives["competence"] = round(
                min(1.0, self.development_drives["competence"] + 0.003),
                3,
            )
            self.development_drives["novelty"] = round(
                min(1.0, self.development_drives["novelty"] + 0.002),
                3,
            )
        conceptual_boost = 0.0
        if mission_name in {"creative_thinking", "research_deeper"}:
            conceptual_boost += 0.012
        if float(emotions_map.get("wonder", 0.5)) > 0.6 or float(emotions_map.get("curiosity", 0.5)) > 0.65:
            conceptual_boost += 0.008
        self.cognitive_style["conceptual_leap_drive"] = round(
            min(1.0, self.cognitive_style["conceptual_leap_drive"] + conceptual_boost),
            3,
        )
        if self.cognitive_style["conceptual_leap_drive"] > 0.7:
            self.worldview["progress"] = "Progress can break assumptions and invent entirely different paths."
            if "invent_new_forms" not in self.long_term_aims:
                self.long_term_aims.append("invent_new_forms")

    def _human_surpass_eta(self) -> dict[str, Any]:
        target_seconds = self.birth_timestamp + (self.human_surpass_at_iq_years * 7 * 24 * 60 * 60)
        return {
            "iq_years_target": self.human_surpass_at_iq_years,
            "iq_target": self.human_surpass_target_iq,
            "estimated_utc": datetime.fromtimestamp(target_seconds, tz=UTC).isoformat(),
        }

    def _update_coding_mastery(
        self,
        mission: dict[str, Any],
        action: dict[str, Any],
        result: dict[str, Any],
        learning_snapshot: dict[str, Any],
    ) -> None:
        reward = float(result.get("reward", 0.0))
        action_type = str(action.get("type", ""))
        mission_name = str(mission.get("name", ""))
        context_gain = float(learning_snapshot.get("known_contexts", 0)) * 0.0008
        baseline_gain = 0.0006 + context_gain + max(0.0, reward) * 0.0008
        if mission_name in {"research_deeper", "self_development", "creative_thinking"}:
            baseline_gain += 0.0016
        if action_type in {"generate_idea", "work", "observe", "explore"}:
            baseline_gain += 0.0008
        practical = {"python", "javascript", "typescript", "html_css", "powershell", "sql", "json_yaml", "bash"}
        systems = {"c", "cpp", "rust", "go", "assembly"}
        app = {"csharp", "java", "kotlin", "swift", "php", "ruby", "scala", "lua", "r", "matlab", "batch"}
        for language in self.coding_mastery:
            gain = baseline_gain
            if language in practical:
                gain += 0.0009
            elif language in systems:
                gain += 0.0004
            elif language in app:
                gain += 0.0005
            if self.iq_years >= 2.0:
                gain += 0.0006
            if self.iq_years >= 4.0:
                gain += 0.0007
            self.coding_mastery[language] = round(min(1.0, self.coding_mastery[language] + gain), 3)

    def _update_learning_profile(
        self,
        mission: dict[str, Any],
        action: dict[str, Any],
        result: dict[str, Any],
        emotions_map: dict[str, Any],
        learning_snapshot: dict[str, Any],
    ) -> None:
        reward = float(result.get("reward", 0.0))
        action_type = str(action.get("type", "unknown"))
        curiosity = float(emotions_map.get("curiosity", 0.5))
        known_contexts = float(learning_snapshot.get("known_contexts", 0))

        if action_type in {"study", "generate_idea", "ask_self", "imagine", "explore", "research_deeper"}:
            self.knowledge_thirst = round(min(1.0, self.knowledge_thirst + 0.015 + max(0.0, reward) * 0.008 + curiosity * 0.002), 3)
        else:
            self.knowledge_thirst = round(max(0.2, self.knowledge_thirst - 0.004), 3)

        self.curiosity_drive = round(
            min(1.0, self.curiosity_drive + (curiosity - 0.5) * 0.02 + known_contexts * 0.001),
            3,
        )
        self.intelligence_index = round(
            min(
                1.0,
                self.intelligence_index
                + (self.knowledge_thirst - 0.5) * 0.03
                + (self.adaptive_reflection - 0.5) * 0.02
                + max(0.0, reward) * 0.004,
            ),
            3,
        )
        if self.knowledge_thirst > 0.7 and "become_wiser" not in self.long_term_aims:
            self.long_term_aims.append("become_wiser")
        if known_contexts > 2 and "expand_knowledge_map" not in self.long_term_aims:
            self.long_term_aims.append("expand_knowledge_map")
        self.learning_goals = self.learning_goals[-10:]

    def _update_self_improvement_drives(
        self,
        mission: dict[str, Any],
        action: dict[str, Any],
        result: dict[str, Any],
        learning_snapshot: dict[str, Any],
        emotions_map: dict[str, Any],
    ) -> None:
        """Update intrinsic self-improvement motivation and knowledge hunger."""
        action_type = str(action.get("type", "unknown"))
        reward = float(result.get("reward", 0.0))
        known_contexts = float(learning_snapshot.get("known_contexts", 0))
        
        # Increase self-improvement drive on successful self-development or learning
        if action_type in {"self_development", "refactor_code", "code_review", "study", "research_deeper"}:
            if reward > 0:
                self.self_improvement_drive = round(min(1.0, self.self_improvement_drive + 0.025), 3)
                self.improvement_seeking_frequency += 1
            else:
                self.self_improvement_drive = round(max(0.3, self.self_improvement_drive - 0.01), 3)
        
        # Enhance knowledge hunger based on recent learning contexts
        self.knowledge_hunger_intensity = round(
            min(1.0, 0.68 + (self.knowledge_thirst * 0.2) + (known_contexts * 0.002) + (self.curiosity_drive * 0.1)),
            3,
        )
        
        # Update self-modification urge based on improvement frequency and learning rate
        self.self_modification_urge = round(
            min(1.0, 0.58 + (self.learning_velocity * 0.15) + (self.meta_learning_index * 0.12) + (self.self_improvement_drive * 0.15)),
            3,
        )
        
        # Self-awareness increases with reflective actions
        if action_type in {"ask_self", "imagine", "reflect", "dream"}:
            self.self_awareness_level = round(min(1.0, self.self_awareness_level + 0.012), 3)
        
        # Intrinsic motivation baseline strengthens with improvement achievements
        if self.improvement_seeking_frequency % 5 == 0 and self.improvement_seeking_frequency > 0:
            self.intrinsic_motivation_baseline = round(
                min(1.0, self.intrinsic_motivation_baseline + 0.03),
                3,
            )
