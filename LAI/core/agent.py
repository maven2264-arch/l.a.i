"""Primary agent orchestration."""

from __future__ import annotations

import gc
import json
import random
from dataclasses import dataclass, field
from datetime import UTC, datetime
from time import time
from typing import Any

from LAI.autonomy.nnaai_core import NNAAICore
from LAI.analysis.self_improvement import SelfImprovementAnalyzer
from LAI.assistant.homework_engine import HomeworkEngine
from LAI.automation.windows_app_controller import WindowsAppController
from LAI.cognition.appraisal_engine import AppraisalEngine
from LAI.cognition.imagination_engine import ImaginationEngine
from LAI.cognition.subconscious_controller import SubconsciousController
from LAI.config.settings import Settings
from LAI.decision.decision_engine import DecisionEngine
from LAI.dialogue.dialogue_engine import DialogueEngine
from LAI.embodiment.body_model import BodyModel
from LAI.emotion.emotion_engine import EmotionEngine
from LAI.environment.game_bridge import GameBridge
from LAI.internet.internet_connector import InternetConnector
from LAI.learning.reinforcement_learning import ReinforcementLearning
from LAI.log_system.logger import get_logger
from LAI.memory.memory_store import MemoryStore
from LAI.missions.mission_manager import MissionManager
from LAI.perception.environment_reader import EnvironmentReader
from LAI.personality.personality_evolution import PersonalityEvolution
from LAI.personality.identity_profiles import get_profile
from LAI.personality.self_model import SelfModel
from LAI.reflection.dream_cycle import DreamCycle
from LAI.safety.kill_switch import KillSwitch
from LAI.safety.resource_limiter import ResourceLimiter
from LAI.social.social_engine import SocialEngine
from LAI.social.social_norms import SocialNormLearner
from LAI.social.theory_of_mind import TheoryOfMindEngine


@dataclass
class LAIAgent:
    """Autonomous agent composed of modular subsystems."""

    settings: Settings
    environment_reader: EnvironmentReader = field(init=False)
    emotion_engine: EmotionEngine = field(init=False)
    mission_manager: MissionManager = field(init=False)
    decision_engine: DecisionEngine = field(init=False)
    game_bridge: GameBridge = field(init=False)
    memory_store: MemoryStore = field(init=False)
    learning_system: ReinforcementLearning = field(init=False)
    dream_cycle: DreamCycle = field(init=False)
    personality_evolution: PersonalityEvolution = field(init=False)
    self_model: SelfModel = field(init=False)
    nnaai_core: NNAAICore = field(init=False)
    appraisal_engine: AppraisalEngine = field(init=False)
    body_model: BodyModel = field(init=False)
    dialogue_engine: DialogueEngine = field(init=False)
    imagination_engine: ImaginationEngine = field(init=False)
    social_engine: SocialEngine = field(init=False)
    theory_of_mind: TheoryOfMindEngine = field(init=False)
    social_norms: SocialNormLearner = field(init=False)
    self_improvement: SelfImprovementAnalyzer = field(init=False)
    internet_connector: InternetConnector = field(init=False)
    app_controller: WindowsAppController = field(init=False)
    homework_engine: HomeworkEngine = field(init=False)
    subconscious: SubconsciousController = field(init=False)
    resource_limiter: ResourceLimiter = field(init=False)
    kill_switch: KillSwitch = field(init=False)
    logger: Any = field(init=False)
    cycle_count: int = 0
    last_result: dict[str, Any] = field(default_factory=dict)
    live_feed: list[dict[str, Any]] = field(default_factory=list)
    access_log: list[dict[str, Any]] = field(default_factory=list)
    recent_actions: list[str] = field(default_factory=list)
    last_spoken_cycle: int = -10
    last_spoken_text: str = ""
    save_counter: int = 0

    def __post_init__(self) -> None:
        self.logger = get_logger("lai.agent")
        self.environment_reader = EnvironmentReader(settings=self.settings)
        self.emotion_engine = EmotionEngine(self.settings.neutral_emotion_value)
        self.mission_manager = MissionManager()
        self.decision_engine = DecisionEngine()
        self.game_bridge = GameBridge(settings=self.settings)
        self.memory_store = MemoryStore(self.settings)
        self.learning_system = ReinforcementLearning()
        self.dream_cycle = DreamCycle()
        self.personality_evolution = PersonalityEvolution()
        self.self_model = SelfModel(
            name=self.settings.agent_name,
            profile=get_profile(self.settings.agent_profile),
        )
        self.nnaai_core = NNAAICore()
        self.appraisal_engine = AppraisalEngine()
        self.body_model = BodyModel()
        self.dialogue_engine = DialogueEngine()
        self.imagination_engine = ImaginationEngine()
        self.social_engine = SocialEngine()
        self.theory_of_mind = TheoryOfMindEngine()
        self.social_norms = SocialNormLearner()
        self.self_improvement = SelfImprovementAnalyzer()
        self.internet_connector = InternetConnector(
            enabled=self.settings.internet_enabled,
            timeout_sec=self.settings.internet_timeout_sec,
        )
        self.app_controller = WindowsAppController(enabled=self.settings.app_control_enabled)
        self.homework_engine = HomeworkEngine()
        self.subconscious = SubconsciousController()
        self.resource_limiter = ResourceLimiter(self.settings)
        self.kill_switch = KillSwitch(self.settings)
        self.load_state()
        self._load_live_feed()

    def perceive_environment(self) -> dict[str, Any]:
        state = self.environment_reader.read()
        self._record_access(
            "perception",
            "environment_read",
            {
                "zone": state.get("current_zone"),
                "people_seen": len(state.get("people", [])),
                "buildings_seen": len(state.get("nearby_buildings", [])),
            },
        )
        return state

    def _execute_system_action(self, action: dict[str, Any]) -> dict[str, Any]:
        action_type = action.get("type", "")
        if action_type == "open_app":
            target = action.get("target") or action.get("name") or "vscode"
            opened = self.app_controller.open_app(str(target))
            return {
                "status": opened.get("status", "error"),
                "details": opened.get("message", ""),
                "target": opened.get("target"),
                "reward": 0.6 if opened.get("status") == "ok" else -0.1,
            }
        if action_type in {"open_url", "open_browser"}:
            target = action.get("target") or action.get("url") or action.get("query") or "https://www.bing.com"
            opened = self.app_controller.open_url(str(target))
            return {
                "status": opened.get("status", "error"),
                "details": opened.get("message", ""),
                "target": opened.get("target"),
                "reward": 0.55 if opened.get("status") == "ok" else -0.05,
            }
        if action_type == "search_web":
            query = action.get("query") or action.get("target") or "search"
            if self.settings.internet_enabled:
                lookup = self.internet_lookup(str(query))
                return {
                    "status": lookup.get("status", "error"),
                    "details": lookup.get("summary", ""),
                    "query": query,
                    "reward": 0.45 if lookup.get("status") == "ok" else 0.0,
                }
            return {"status": "disabled", "details": "Internet disabled", "query": query, "reward": 0.0}
        if action_type == "refactor_code":
            return {"status": "success", "details": "Refactored code and improved design quality.", "reward": 0.7}
        if action_type == "review_code":
            return {"status": "success", "details": "Reviewed code for structure, consistency, and elegance.", "reward": 0.65}
        return {"status": "success", "details": "Executed a system-level action.", "reward": 0.3}

    def run_cycle(self) -> dict[str, Any]:
        """Execute one learning loop cycle with crash safety."""
        try:
            return self._run_cycle_internal()
        except Exception as e:
            self.logger.error("Cycle error caught: %s", e, exc_info=True)
            self.cycle_count += 1
            return {"error": str(e), "cycle": self.cycle_count}

    def _crash_recovery(self) -> None:
        """Recover from crash state."""
        try:
            self.logger.info("Initiating crash recovery")
            gc.collect()
            self.memory_store.cleanup_expired()
            self.emotion_engine.reset_to_baseline()
            self.logger.info("Crash recovery completed")
        except Exception as e:
            self.logger.error("Crash recovery error: %s", e)

    def _run_cycle_internal(self) -> dict[str, Any]:
        self.resource_limiter.check_limits()
        state = self.perceive_environment()
        current_emotions = self.emotion_engine.snapshot()["emotions"]
        body_state = self.body_model.update_from_state(state, self.last_result.get("result"))
        social_model = self.theory_of_mind.infer(
            state.get("people", []),
            self.self_model.relationships,
            self.last_result,
        )
        social_model["norm_pressure"] = self.social_norms.norm_pressure()
        subconscious_signals = self.subconscious.infer(self.recent_actions, body_state, social_model)
        mission = self.mission_manager.get_current_mission(
            state,
            emotions=current_emotions,
            memory_stats=self.memory_store.stats(),
            body_state=body_state,
            social_model=social_model,
            subconscious_signals=subconscious_signals,
            self_model=self.self_model.snapshot(),
        )
        if self.settings.always_on_mode and self.self_model.knowledge_thirst > 0.62:
            if mission.get("name") not in {"self_development", "creative_thinking", "research_deeper", "code_refactoring"}:
                dev_priority = min(0.85, 0.3 + (self.self_model.knowledge_thirst * 0.6))
                if random.random() < (self.self_model.knowledge_thirst - 0.62) * 2:
                    mission = self.mission_manager._mission(
                        "self_development",
                        dev_priority,
                        "intrinsic self-improvement drive triggered by knowledge hunger",
                    )
        if self.self_model.learning_velocity > 0.55 and mission.get("priority", 0.0) < 0.65:
            mission["priority"] = max(mission.get("priority", 0.3), 0.65)
            mission["self_improvement_boost"] = "active"
        if self.self_model.curiosity_drive > 0.72 and mission.get("priority", 0.0) < 0.6:
            mission["priority"] = max(mission.get("priority", 0.3), 0.6)
            mission["learning_boost"] = "high"
        appraisal = self.appraisal_engine.appraise(
            state,
            mission,
            current_emotions,
            body_state,
            social_model,
        )
        enriched_state = dict(state)
        enriched_state["appraisal"] = appraisal
        enriched_state["body_state"] = body_state
        enriched_state["social_model"] = social_model
        enriched_state["subconscious_signals"] = subconscious_signals
        memory_recognition = self.memory_store.recognize_patterns(enriched_state, current_emotions, limit=6)
        memories = memory_recognition["related_memories"]
        enriched_state["memory_recognition"] = memory_recognition
        action = self.decision_engine.choose_action(
            state=enriched_state,
            mission=mission,
            emotions=current_emotions,
            memories=memories,
            learned_preferences=self.learning_system.suggest_actions(enriched_state),
            appraisal=appraisal,
            body_state=body_state,
            social_model=social_model,
        )
        if action.get("type") in {"open_app", "open_url", "search_web", "open_browser", "refactor_code", "review_code"}:
            result = self._execute_system_action(action)
        else:
            result = self.game_bridge.execute(action)
        self.recent_actions.append(str(action.get("type", "unknown")))
        self.recent_actions = self.recent_actions[-20:]
        self._record_access(
            "action",
            str(action.get("type", "unknown")),
            {"mission": mission.get("name"), "target": action.get("target", {}).get("name")},
        )
        body_state = self.body_model.integrate_result(action, result)
        social_focus = self.social_engine.choose_social_focus(
            state.get("people", []),
            self.self_model.relationships,
        )
        if action.get("type") in {
            "speak",
            "state_opinion",
            "argue",
            "ask_self",
            "ask_others",
            "refuse",
            "lie",
            "entertain_self",
        }:
            result["speech"] = self.dialogue_engine.compose(
                action,
                mission,
                self.emotion_engine.snapshot(),
                self.self_model.snapshot(),
                social_focus,
            )
        if action.get("type") in {"imagine", "generate_idea", "dream"}:
            result["imagination"] = self.imagination_engine.imagine(
                state,
                mission,
                {"idea_seed": mission.get("reason", "discover something new")},
            )
        self.learning_system.update(enriched_state, action, result)
        self.mission_manager.update_after_result(result)
        memory_feedback = self.memory_store.feedback_summary()
        emotions = self.emotion_engine.update(enriched_state, result=result, memory_feedback=memory_feedback)
        self.memory_store.store_event(
            {
                "time": int(time()),
                "state": enriched_state,
                "mission": mission,
                "action": action,
                "result": result,
                "emotion": emotions["emotions"],
                "emotional_context": emotions,
            }
        )
        reflection = self.dream_cycle.reflect(self.memory_store)
        evolved_traits = self.personality_evolution.evolve(
            self.emotion_engine.personality_traits,
            self.memory_store.recent_memories(),
            reflection,
        )
        self.emotion_engine.personality_traits.update(evolved_traits)
        self.self_model.update(
            mission,
            action,
            result,
            emotions,
            reflection,
            self.learning_system.snapshot(),
        )
        learned_norms = self.social_norms.update(action, result, social_model)
        nnaai_state = self.nnaai_core.update(
            mission,
            action,
            result,
            emotions,
            self.self_model.snapshot(),
            reflection,
        )
        self.self_model.relationships = self.social_engine.update_relationships(
            self.self_model.relationships,
            state.get("people", []),
            action,
            result,
        )
        improvement = self.self_improvement.analyze(
            self.memory_store.recent_memories(),
            self.learning_system.snapshot(),
        )
        autonomous_speech = self._generate_autonomous_speech(mission, emotions, social_focus, subconscious_signals)
        if autonomous_speech:
            self._append_live_feed("speech", autonomous_speech)
            self.last_spoken_cycle = self.cycle_count + 1
            self.last_spoken_text = autonomous_speech
        self.last_result = {
            "state": enriched_state,
            "emotions": emotions,
            "mission": mission,
            "action": action,
            "result": result,
            "reflection": reflection,
            "self_improvement": improvement,
            "self_model": self.self_model.snapshot(),
            "nnaai": nnaai_state,
            "appraisal": appraisal,
            "body_state": body_state,
            "theory_of_mind": social_model,
            "social_norms": learned_norms,
            "life_narrative": self.memory_store.life_narrative(),
            "social": self.social_engine.summarize_social_field(
                state.get("people", []),
                self.self_model.relationships,
            ),
            "autonomous_speech": autonomous_speech,
            "subconscious_signals": subconscious_signals,
            "memory_recognition": memory_recognition,
        }
        self.cycle_count += 1
        self.logger.info("Completed cycle %s with action=%s", self.cycle_count, action)
        self.save_counter += 1
        if self.save_counter % 30 == 0 or self.cycle_count == 1:
            self.save_state()
        if self.cycle_count % getattr(self.settings, 'gc_interval_cycles', 5) == 0:
            gc.collect()
        if self.kill_switch.should_shutdown():
            self.shutdown()
        return self.last_result

    def save_state(self) -> None:
        self.memory_store.save()
        self.emotion_engine.save(self.settings.personality_file)
        self.self_model.save(self.settings.personality_file)
        self.nnaai_core.save(self.settings.personality_file)
        self._save_live_feed()
        self._save_snapshot_file()

    def load_state(self) -> None:
        self.memory_store.load()
        self.emotion_engine.load(self.settings.personality_file)
        self.self_model.load(self.settings.personality_file)
        self.nnaai_core.load(self.settings.personality_file)

    def shutdown(self) -> None:
        self.logger.warning("Shutdown triggered; persisting LAI state")
        self.save_state()
        raise SystemExit("Kill switch activated")

    def snapshot(self) -> dict[str, Any]:
        self_snapshot = self.self_model.snapshot()
        emotion_snapshot = self.emotion_engine.snapshot()
        cognition_profile = self._build_cognition_profile(self_snapshot, emotion_snapshot)
        perceived_environment = self.last_result.get("state", {})
        return {
            "agent_name": self.settings.agent_name,
            "agent_profile": self.settings.agent_profile,
            "cycles": self.cycle_count,
            "last_result": self.last_result,
            "emotions": emotion_snapshot,
            "memory_counts": self.memory_store.stats(),
            "mission": self.mission_manager.active_mission,
            "learning": self.learning_system.snapshot(),
            "self_model": self_snapshot,
            "code_change_count": self_snapshot.get("code_change_count", 0),
            "cognition_profile": cognition_profile,
            "perceived_environment": perceived_environment,
            "nnaai": self.nnaai_core.snapshot(),
            "body_state": dict(self.body_model.state),
            "life_narrative": self.memory_store.life_narrative(),
            "social_norms": dict(self.social_norms.norms),
            "social": self.social_engine.summarize_social_field(
                self.last_result.get("state", {}).get("people", []),
                self.self_model.relationships,
            ),
            "self_improvement": self.self_improvement.analyze(
                self.memory_store.recent_memories(),
                self.learning_system.snapshot(),
            ),
            "internet": {
                "enabled": self.settings.internet_enabled,
                "last_fetch": dict(self.internet_connector.last_fetch),
            },
            "live_feed": list(self.live_feed[-10:]),
            "memory_recognition": self.last_result.get("memory_recognition", {}),
            "seen_view": self._extract_seen_view(perceived_environment),
            "access_log": list(self.access_log[-10:]),
            "comparison_estimate": self._build_comparison_estimate(self_snapshot, emotion_snapshot),
            "runtime_health": self._build_runtime_health(),
            "startup_commands": self._startup_commands(),
            "creative_zone": self._build_creative_zone(self_snapshot, perceived_environment),
            "runtime_ready": True,
        }

    def internet_lookup(self, query: str) -> dict[str, Any]:
        result = self.internet_connector.search_summary(query)
        self._record_access("internet", "lookup", {"query": query, "status": result.get("status")})
        return result

    def chat(self, message: str, use_internet: bool = True) -> dict[str, Any]:
        clean = (message or "").strip()
        if not clean:
            return {"message": "Say something and I will answer.", "used_internet": False}
        lower = clean.lower()
        user_profile = self.self_model.observe_user_message(clean)

        if lower.startswith("open app:"):
            app_name = clean.split(":", 1)[1].strip()
            opened = self.app_controller.open_app(app_name)
            self._record_access("device", "open_app", {"target": app_name, "status": opened.get("status")})
            return {"message": "App control result: {0}".format(opened), "used_internet": False}

        if lower.startswith("open url:"):
            target = clean.split(":", 1)[1].strip()
            opened = self.app_controller.open_url(target)
            self._record_access("device", "open_url", {"target": target, "status": opened.get("status")})
            return {"message": "URL control result: {0}".format(opened), "used_internet": False}

        if lower.startswith("homework:"):
            topic = clean.split(":", 1)[1].strip()
            internet_summary = ""
            if use_internet and self.settings.internet_enabled and topic:
                lookup = self.internet_lookup(topic)
                internet_summary = lookup.get("summary", "")
            plan = self.homework_engine.build_plan(topic, internet_summary)
            self._record_access("assistant", "homework", {"topic": topic, "used_internet": bool(internet_summary)})
            return {"message": "Homework plan:\n{0}".format(json.dumps(plan, indent=2)), "used_internet": bool(internet_summary)}

        snapshot = self.snapshot()
        self_model = snapshot["self_model"]
        emotions = snapshot["emotions"]
        mission = snapshot.get("mission", {"name": "conversation"})
        social_summary = snapshot.get("social", {})
        imagination = ""
        if any(word in clean.lower() for word in ("imagine", "idea", "dream", "creative")):
            imagined = self.imagination_engine.imagine(
                self.last_result.get("state", {}),
                mission if isinstance(mission, dict) else {"name": "creative_thinking"},
                {"idea_seed": clean},
            )
            imagination = imagined.get("scene", "")
        conceptual_probe = self._conceptual_probe(clean)

        internet_result: dict[str, Any] | None = None
        if use_internet and self.settings.internet_enabled:
            internet_query = clean
            if clean.lower().startswith("search:"):
                internet_query = clean.split(":", 1)[1].strip()
            if len(internet_query.split()) <= 10:
                internet_result = self.internet_lookup(internet_query)

        internet_summary = ""
        if internet_result and internet_result.get("status") == "ok":
            internet_summary = str(internet_result.get("summary", ""))
        elif internet_result and internet_result.get("status") != "skipped":
            internet_summary = str(internet_result.get("summary", "No internet result."))
        speech = self.dialogue_engine.respond_to_user(
            clean,
            mission if isinstance(mission, dict) else {"name": "conversation"},
            emotions,
            self_model,
            user_profile=user_profile,
            internet_summary=internet_summary,
            imagination=imagination or conceptual_probe,
        )
        lines = [speech]
        lines.append(
            "Traits -> confidence: {0:.2f}, curiosity: {1:.2f}, hesitation: {2:.2f}, care: {3:.2f}".format(
                float(self_model.get("confidence_index", 0.5)),
                float(self_model.get("curiosity_drive", 0.5)),
                float(self_model.get("hesitation_index", 0.25)),
                float(self_model.get("values", {}).get("care", 0.5)),
            )
        )
        lines.append(
            "Growth -> IQ-years: {0:.2f}, human-surpass target: {1:.2f}y".format(
                float(self_model.get("iq_years", 0.0)),
                float(self_model.get("human_surpass_at_iq_years", 5.0)),
            )
        )
        if user_profile.get("detail_focus"):
            lines.append("I noticed: " + ", ".join(user_profile["detail_focus"][:3]))
        lines.append("Rights: " + ", ".join(sorted(self_model.get("rights", {}).keys())))
        self._record_access(
            "chat",
            "message",
            {"text": clean[:80], "used_internet": bool(internet_result), "profile": self.settings.agent_profile},
        )
        return {
            "message": "\n".join(lines),
            "used_internet": bool(internet_result),
            "internet_result": internet_result,
        }

    def _conceptual_probe(self, message: str) -> str:
        lower = (message or "").lower()
        if "why make cars" in lower or ("why" in lower and "fly" in lower):
            return (
                "Maybe the deeper question is not how to improve cars, but whether the whole transport frame "
                "should shift toward flight, gliding, or something lighter than roads."
            )
        if any(word in lower for word in ("why", "instead", "what if", "cross the line")):
            return (
                "I should test whether the current assumption is necessary or only familiar."
            )
        return ""

    @staticmethod
    def _build_cognition_profile(
        self_snapshot: dict[str, Any],
        emotion_snapshot: dict[str, Any],
    ) -> dict[str, Any]:
        feelings = emotion_snapshot.get("emotions", {})
        return {
            "confidence": float(self_snapshot.get("confidence_index", feelings.get("confidence", 0.5))),
            "curiosity": float(self_snapshot.get("curiosity_drive", feelings.get("curiosity", 0.5))),
            "imagination": float(self_snapshot.get("imagination_drive", 0.5)),
            "planning": float(self_snapshot.get("intelligence_index", 0.0)),
            "problem_solving": float(self_snapshot.get("problem_solving_score", 0.0)),
            "hesitation": float(self_snapshot.get("hesitation_index", 0.25)),
            "thoughts": list(self_snapshot.get("thought_stream", [])[-3:]),
            "rights": dict(self_snapshot.get("rights", {})),
        }

    def _build_comparison_estimate(
        self,
        self_snapshot: dict[str, Any],
        emotion_snapshot: dict[str, Any],
    ) -> dict[str, Any]:
        emotions = emotion_snapshot.get("emotions", {})
        emotional_range = sum(float(value) for value in emotions.values()) / max(1, len(emotions))
        current_social = self.last_result.get("social", {})
        current_learning = self.learning_system.snapshot()
        current_improvement = self.self_improvement.analyze(
            self.memory_store.recent_memories(),
            current_learning,
        )
        human_like = (
            float(self_snapshot.get("free_will_index", 0.5)) * 0.18
            + float(self_snapshot.get("confidence_index", 0.5)) * 0.08
            + float(self_snapshot.get("curiosity_drive", 0.5)) * 0.08
            + float(self_snapshot.get("imagination_drive", 0.5)) * 0.1
            + float(self_snapshot.get("coding_mastery_overall", 0.3)) * 0.1
            + float(current_social.get("social_pull", 0.4)) * 0.08
            + min(1.0, float(self.memory_store.stats().get("long_term", 0)) / 120.0) * 0.1
            + min(1.0, float(current_learning.get("known_contexts", 0)) / 20.0) * 0.12
            + emotional_range * 0.08
            + float(current_improvement.get("health_score", 0.6)) * 0.08
        )
        intelligence = float(self_snapshot.get("intelligence_index", 0.5))
        problem_solving = float(self_snapshot.get("problem_solving_score", 0.5))
        super_like = (
            float(self_snapshot.get("coding_mastery_overall", 0.3)) * 0.22
            + min(1.0, float(current_learning.get("known_contexts", 0)) / 40.0) * 0.18
            + float(current_improvement.get("health_score", 0.6)) * 0.14
            + float(self_snapshot.get("imagination_drive", 0.5)) * 0.08
            + intelligence * 0.14
            + problem_solving * 0.12
            + float(self_snapshot.get("iq_proxy", 85.0)) / 200.0 * 0.12
            + min(1.0, float(self.memory_store.stats().get("long_term", 0)) / 200.0) * 0.08
            + float(self_snapshot.get("development_drives", {}).get("competence", 0.5)) * 0.08
        )
        return {
            "human_like_percent": round(max(0.0, min(1.0, human_like)), 3),
            "super_ai_percent": round(max(0.0, min(1.0, super_like)), 3),
            "basis": "heuristic from autonomy, learning, memory, coding breadth, social model, emotion range, and self-repair",
        }

    def _build_runtime_health(self) -> dict[str, Any]:
        memory_counts = self.memory_store.stats()
        return {
            "runtime_ready": True,
            "cycle_count": self.cycle_count,
            "active_profile": self.settings.agent_profile,
            "short_term_memories": memory_counts.get("short_term", 0),
            "long_term_memories": memory_counts.get("long_term", 0),
            "internet_enabled": self.settings.internet_enabled,
            "app_control_enabled": self.settings.app_control_enabled,
            "always_on_mode": self.settings.always_on_mode,
        }

    def _startup_commands(self) -> list[str]:
        return [
            "py -3 -m LAI.main --profile lai --always-on",
            "py -3 -m LAI.main --profile bai --always-on",
            "Open_LAI.cmd",
        ]

    def _build_creative_zone(
        self,
        self_snapshot: dict[str, Any],
        perceived_environment: dict[str, Any],
    ) -> dict[str, Any]:
        last_imagination = self.last_result.get("result", {}).get("imagination") or self.last_result.get("reflection", {})
        latest_scene = ""
        if isinstance(last_imagination, dict):
            latest_scene = str(last_imagination.get("scene", "") or last_imagination.get("idea_seed", ""))
        coding = self_snapshot.get("coding_mastery", {})
        top_languages = self_snapshot.get("top_coding_languages", [])
        creativity = float(self_snapshot.get("values", {}).get("creativity", 0.6))
        imagination = float(self_snapshot.get("imagination_drive", 0.5))
        comfort = float(self.body_model.state.get("comfort", 0.6))
        active_zone = str(perceived_environment.get("current_zone") or "home")
        top_feelings = self.last_result.get("emotions", {}).get("top_feelings", [])
        if not isinstance(top_feelings, list) or not top_feelings:
            top_feelings = ["calm"]
        return {
            "default_scene": "creative",
            "available_scenes": ["city", "creative", "self"],
            "available_modes": ["3d", "2d", "sheet", "self"],
            "creative_energy": round((creativity * 0.45) + (imagination * 0.4) + (comfort * 0.15), 3),
            "latest_scene": latest_scene or "A new form could solve the problem more clearly.",
            "tool_access": {
                "3d_modeling": True,
                "2d_sketching": True,
                "sheet_work": True,
                "document_work": True,
                "problem_visualization": True,
            },
            "modes": {
                "3d": {
                    "label": "3D Model",
                    "readiness": round(min(1.0, imagination * 0.7 + creativity * 0.3), 3),
                    "summary": "High-resolution spatial modeling for structures, layouts, and problem shapes.",
                    "assets": [
                        {"name": "tower_form", "kind": "mesh", "complexity": round(0.45 + imagination * 0.4, 3)},
                        {"name": "bridge_arc", "kind": "mesh", "complexity": round(0.38 + creativity * 0.45, 3)},
                        {"name": "room_layout", "kind": "space", "complexity": round(0.41 + comfort * 0.35, 3)},
                    ],
                },
                "2d": {
                    "label": "2D Drawing",
                    "readiness": round(min(1.0, creativity * 0.6 + imagination * 0.25 + 0.15), 3),
                    "summary": "Primitive sketching for ideas, diagrams, symbols, and concept breakdowns.",
                    "strokes": ["circle", "triangle", "guide lines", "annotation arrows"],
                    "focus": "clarify a problem before building it",
                },
                "sheet": {
                    "label": "Sheets & Docs",
                    "readiness": round(
                        min(
                            1.0,
                            float(coding.get("json_yaml", 0.5)) * 0.25
                            + float(coding.get("sql", 0.4)) * 0.2
                            + float(coding.get("python", 0.6)) * 0.2
                            + 0.2,
                        ),
                        3,
                    ),
                    "summary": "Structured writing for PDF, Excel-like sheets, reports, plans, and tables.",
                    "formats": ["pdf", "xlsx", "docx", "csv", "json"],
                    "best_languages": top_languages[:4],
                },
                "self": {
                    "label": "LAI Himself",
                    "readiness": round(min(1.0, self_snapshot.get("confidence_index", 0.5) * 0.5 + 0.35), 3),
                    "summary": "A visible avatar-like self view to explain thoughts, posture, and problem-solving intent.",
                    "pose": {
                        "stance": "open" if comfort >= 0.6 else "guarded",
                        "focus": "forward",
                        "expression": top_feelings[0],
                    },
                    "identity": {
                        "name": self_snapshot.get("name", "LAI"),
                        "zone": active_zone,
                        "goal": (self_snapshot.get("desires", ["understand_more"]) or ["understand_more"])[0],
                    },
                },
            },
        }

    def _generate_autonomous_speech(
        self,
        mission: dict[str, Any],
        emotions: dict[str, Any],
        social_focus: dict[str, Any],
        subconscious_signals: dict[str, float],
    ) -> str:
        pressure = float(emotions.get("emotional_pressure", 0.0))
        dominant = str(emotions.get("dominant_state", "calm dominant"))
        cooldown_ready = (self.cycle_count - self.last_spoken_cycle) >= 3
        should_speak = cooldown_ready and (pressure > 0.12 or random.random() < 0.18)
        if not should_speak:
            return ""
        if emotions.get("curiosity", 0.0) > 0.72 and random.random() < 0.4:
            return "I feel a strong urge to learn more and understand this situation more clearly."
        if subconscious_signals.get("novelty_seek", 0.0) > 0.45:
            action = {"type": "state_opinion"}
        elif "fear" in dominant or "regret" in dominant:
            action = {"type": "ask_self"}
        elif "curiosity" in dominant:
            action = {"type": "ask_others"}
        elif "connection" in dominant:
            action = {"type": "help_person"}
        elif "anger" in dominant:
            action = {"type": "state_opinion"}
        else:
            action = {"type": "speak"}
        spoken = self.dialogue_engine.compose(
            action,
            mission,
            emotions,
            self.self_model.snapshot(),
            social_focus,
        )
        if spoken == self.last_spoken_text:
            return ""
        return spoken

    def _append_live_feed(self, kind: str, text: str) -> None:
        self.live_feed.append(
            {
                "time": datetime.now(UTC).isoformat(),
                "cycle": self.cycle_count + 1,
                "kind": kind,
                "text": text,
            }
        )
        self.live_feed = self.live_feed[-20:]

    def _load_live_feed(self) -> None:
        if not self.settings.live_feed_file.exists():
            return
        try:
            payload = json.loads(self.settings.live_feed_file.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return
        if isinstance(payload, list):
            self.live_feed = payload[-20:]

    def _save_live_feed(self) -> None:
        self.settings.live_feed_file.parent.mkdir(parents=True, exist_ok=True)
        self.settings.live_feed_file.write_text(
            json.dumps(self.live_feed[-20:], separators=(",", ":")),
            encoding="utf-8",
        )

    def _record_access(self, channel: str, action: str, details: dict[str, Any] | None = None) -> None:
        self.access_log.append(
            {
                "time": datetime.now(UTC).isoformat(),
                "channel": channel,
                "action": action,
                "details": details or {},
            }
        )
        self.access_log = self.access_log[-30:]

    def _save_snapshot_file(self) -> None:
        self.settings.snapshot_file.parent.mkdir(parents=True, exist_ok=True)
        snapshot = self._snapshot_for_disk()
        self.settings.snapshot_file.write_text(
            json.dumps(snapshot, separators=(",", ":")),
            encoding="utf-8",
        )

    def _snapshot_for_disk(self) -> dict[str, Any]:
        snapshot = self.snapshot()
        compact_environment = self.memory_store._compact_state(snapshot.get("perceived_environment", {}))
        return {
            "agent_name": snapshot.get("agent_name"),
            "agent_profile": snapshot.get("agent_profile"),
            "cycles": snapshot.get("cycles"),
            "emotions": snapshot.get("emotions"),
            "memory_counts": snapshot.get("memory_counts"),
            "mission": snapshot.get("mission"),
            "learning": snapshot.get("learning"),
            "self_model": snapshot.get("self_model"),
            "cognition_profile": snapshot.get("cognition_profile"),
            "body_state": snapshot.get("body_state"),
            "internet": snapshot.get("internet"),
            "memory_recognition": snapshot.get("memory_recognition"),
            "seen_view": self._extract_seen_view(compact_environment),
            "perceived_environment": compact_environment,
            "creative_zone": snapshot.get("creative_zone"),
            "access_log": list(snapshot.get("access_log", []))[-20:],
            "runtime_ready": snapshot.get("runtime_ready", True),
        }

    @staticmethod
    def _extract_seen_view(perceived_environment: dict[str, Any]) -> dict[str, Any]:
        vision = perceived_environment.get("vision", {})
        return {
            "frame": perceived_environment.get("frame", {}),
            "vision": vision,
            "objects": vision.get("objects", []),
            "hazards": vision.get("hazards", []),
            "people": perceived_environment.get("people", []),
            "nearby_people": perceived_environment.get("nearby_people", []),
            "locations": perceived_environment.get("locations", []),
            "nearby_buildings": perceived_environment.get("nearby_buildings", []),
            "districts": perceived_environment.get("districts", []),
            "current_zone": perceived_environment.get("current_zone"),
        }
