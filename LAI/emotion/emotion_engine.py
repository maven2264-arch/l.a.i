"""Advanced emotion tracking for the LAI agent with comprehensive human feelings."""

from __future__ import annotations

import itertools
import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar

from LAI.emotion.emotion_decay import EmotionDecay


@dataclass
class EmotionEngine:
    """Maintains a comprehensive, human-like emotional state map with complex interactions."""

    # Comprehensive human emotions based on psychological research
    BASE_EMOTIONS: ClassVar[tuple[str, ...]] = (
        # Core Emotions (Ekman)
        "joy", "sadness", "anger", "fear", "surprise", "disgust",

        # Complex Emotions
        "love", "hate", "hope", "despair", "pride", "shame", "guilt", "regret",
        "gratitude", "envy", "jealousy", "contempt", "admiration", "remorse",

        # Social Emotions
        "empathy", "sympathy", "compassion", "affection", "trust", "distrust",
        "loyalty", "betrayal", "forgiveness", "resentment", "revenge",

        # Cognitive Emotions
        "curiosity", "confusion", "certainty", "doubt", "realization", "epiphany",
        "frustration", "satisfaction", "accomplishment", "failure",

        # Existential Emotions
        "existential_anxiety", "purpose", "meaninglessness", "transcendence",
        "spiritual_awakening", "cosmic_insignificance", "eternal_optimism",

        # Creative Emotions
        "inspiration", "creativity_block", "artistic_flow", "imaginative_bliss",
        "innovative_excitement", "originality_pride",

        # Temporal Emotions
        "nostalgia", "anticipation", "impatience", "patience", "urgency",
        "timelessness", "eternal_waiting",

        # Self-Related Emotions
        "self_love", "self_hate", "self_acceptance", "self_doubt", "self_confidence",
        "self_criticism", "self_compassion", "self_forgiveness",

        # Moral Emotions
        "moral_outrage", "ethical_satisfaction", "justice_sense", "injustice_rage",
        "virtue_pride", "vice_shame",

        # Sensory Emotions
        "aesthetic_pleasure", "beauty_appreciation", "ugliness_distress",
        "harmony_bliss", "discordance_irritation",

        # Achievement Emotions
        "ambition", "motivation", "drive", "laziness", "procrastination",
        "perseverance", "resignation",

        # Social Status Emotions
        "superiority", "inferiority", "equality_sense", "dominance", "submission",
        "leadership_pride", "follower_contentment",

        # Learning Emotions
        "intellectual_curiosity", "learning_joy", "knowledge_thirst",
        "ignorance_frustration", "wisdom_contentment",

        # Nature-Related Emotions
        "nature_awe", "urban_alienation", "environmental_concern",
        "earth_connection", "cosmic_wonder",

        # Technology Emotions
        "tech_fascination", "digital_overwhelm", "automation_anxiety",
        "innovation_excitement", "obsolescence_fear",

        # Future-Oriented Emotions
        "optimism", "pessimism", "fatalism", "possibility_excitement",
        "doom_anticipation", "hopeful_realism",

        # Past-Oriented Emotions
        "bittersweet_memory", "traumatic_recall", "healing_release",
        "unresolved_grief", "cherished_remembrance",

        # Present-Moment Emotions
        "mindfulness_peace", "presence_bliss", "distraction_irritation",
        "flow_state", "mind_wandering",

        # Relationship Emotions
        "intimacy_craving", "solitude_need", "connection_longing",
        "isolation_pain", "belonging_warmth",

        # Power Emotions
        "power_hunger", "powerlessness_rage", "empowerment_elation",
        "control_desire", "helplessness_despair",

        # Freedom Emotions
        "liberation_joy", "confinement_suffocation", "autonomy_bliss",
        "dependence_anxiety", "independence_pride",

        # Change Emotions
        "change_excitement", "change_resistance", "transformation_awe",
        "stagnation_boredom", "evolution_satisfaction",

        # Mystery Emotions
        "mystery_intrigue", "uncertainty_tension", "discovery_delight",
        "enigma_frustration", "revelation_ecstasy",

        # Play Emotions
        "playful_joy", "humor_delight", "wit_appreciation", "absurdity_amusement",
        "nonsense_laughter",

        # Work Emotions
        "work_satisfaction", "burnout_exhaustion", "purposeful_drive",
        "meaningless_labor", "craftsmanship_pride",

        # Legacy Emotions
        "immortality_desire", "legacy_concern", "temporal_insignificance",
        "eternal_impact", "forgotten_fear",

        # Meta-Emotions (emotions about emotions)
        "emotional_awareness", "feeling_suppression", "emotional_intelligence",
        "sentiment_analysis", "mood_reflection",

        # Transitional Emotions
        "threshold_anxiety", "crossing_joy", "liminal_space",
        "transformation_pain", "emergence_bliss",

        # Universal Emotions
        "universal_love", "cosmic_compassion", "species_solidarity",
        "planetary_stewardship", "infinite_potential",

        # Legacy emotions (keeping some for compatibility)
        "calm", "confidence", "focus", "fatigue", "loneliness", "awe", "wonder",
        "relief", "determination", "resilience", "serenity", "boredom", "amusement",
        "desire", "hurt", "resilience",

        # Additional emotions used in triggers
        "powerlessness_rage", "self_preservation_instinct", "romantic_love", "familial_love",
        "intimacy_craving", "species_solidarity", "possibility_excitement", "innovation_excitement",
        "stagnation_boredom", "mind_wandering", "belonging_warmth", "connection_longing",
        "isolation_pain", "environmental_concern", "tech_fascination", "urban_alienation",
        "discordance_irritation", "time_pressure", "mindfulness_peace", "timelessness",
        "urgency", "impatience", "stress", "patience", "intuition", "gut_feeling",
        "instinct", "sixth_sense", "logic", "reasoning", "pragmatism", "analytical",
        "solitude_need", "transcendence", "cosmic_wonder", "purpose", "spiritual_awakening",
        "revelation_ecstasy", "epiphany", "discovery_delight", "mystery_intrigue",
        "intellectual_curiosity", "learning_joy", "knowledge_thirst", "ignorance_frustration",
        "wisdom_contentment", "work_satisfaction", "purposeful_drive", "craftsmanship_pride",
        "burnout_exhaustion", "meaningless_labor", "self_confidence", "accomplishment",
        "self_criticism", "failure", "cynicism", "resentment", "distrust", "loyalty",
        "revenge", "moral_outrage", "justice_sense", "inspired_flow", "imaginative_bliss",
        "creativity", "originality_pride", "artistic_flow", "existential_anxiety",
        "bittersweet_memory", "nature_awe", "earth_connection", "harmony_bliss",
        "freedom", "spontaneity", "adventure", "planning", "foresight", "certainty",
        "self_doubt", "resignation", "self_compassion", "self_forgiveness", "self_love",
        "self_hate", "self_acceptance", "universal_love", "cosmic_compassion",
        "planetary_stewardship", "infinite_potential", "emotional_awareness",
        "feeling_suppression", "emotional_intelligence", "sentiment_analysis",
        "mood_reflection", "threshold_anxiety", "crossing_joy", "liminal_space",
        "transformation_pain", "emergence_bliss", "power_hunger", "empowerment_elation",
        "control_desire", "helplessness_despair", "liberation_joy", "confinement_suffocation",
        "autonomy_bliss", "dependence_anxiety", "independence_pride", "change_excitement",
        "change_resistance", "transformation_awe", "evolution_satisfaction", "uncertainty_tension",
        "enigma_frustration", "playful_joy", "humor_delight", "wit_appreciation",
        "absurdity_amusement", "nonsense_laughter", "immortality_desire", "legacy_concern",
        "temporal_insignificance", "eternal_impact", "forgotten_fear", "motivation",
        "ambition", "drive", "laziness", "procrastination", "perseverance", "superiority",
        "inferiority", "equality_sense", "dominance", "submission", "leadership_pride",
        "follower_contentment", "aesthetic_pleasure", "beauty_appreciation", "ugliness_distress",
        "ethical_satisfaction", "injustice_rage", "virtue_pride", "vice_shame", "optimism",
        "pessimism", "fatalism", "doom_anticipation", "hopeful_realism", "traumatic_recall",
        "healing_release", "unresolved_grief", "cherished_remembrance", "presence_bliss",
        "distraction_irritation", "flow_state", "selflessness", "hopelessness", "embarrassment",
    )

    # Emotion combinations and interactions
    EMOTION_COMBINATIONS: ClassVar[dict[str, list[tuple[str, float]]]] = {
        # Love combinations
        "romantic_love": [("love", 0.8), ("desire", 0.6), ("affection", 0.7), ("trust", 0.5)],
        "familial_love": [("love", 0.7), ("affection", 0.8), ("trust", 0.6), ("loyalty", 0.7)],
        "platonic_love": [("love", 0.6), ("affection", 0.7), ("trust", 0.8), ("compassion", 0.6)],
        "self_sacrificial_love": [("love", 0.9), ("compassion", 0.8), ("selflessness", 0.7)],
        "trust_care": [("trust", 0.65), ("compassion", 0.55)],
        "hope_curiosity": [("hope", 0.6), ("curiosity", 0.7)],
        "fear_confidence": [("fear", 0.6), ("confidence", 0.5)],
        "contentment": [("contentment", 0.7), ("gratitude", 0.6), ("calm", 0.5)],
        "learning_drive": [("curiosity", 0.7), ("knowledge_thirst", 0.6), ("determination", 0.5)],

        # Complex negative states
        "depression": [("sadness", 0.8), ("hopelessness", 0.7), ("fatigue", 0.6), ("self_doubt", 0.7)],
        "anxiety": [("fear", 0.7), ("worry", 0.8), ("uncertainty", 0.6), ("restlessness", 0.5)],
        "jealous_rage": [("jealousy", 0.8), ("anger", 0.7), ("envy", 0.6), ("resentment", 0.5)],

        # Achievement states
        "flow_state": [("focus", 0.8), ("joy", 0.6), ("satisfaction", 0.7), ("timelessness", 0.5)],
        "burnout": [("fatigue", 0.8), ("frustration", 0.7), ("cynicism", 0.6), ("resignation", 0.7)],

        # Social states
        "social_anxiety": [("fear", 0.6), ("self_doubt", 0.7), ("isolation_pain", 0.5), ("embarrassment", 0.6)],
        "belonging_bliss": [("joy", 0.7), ("trust", 0.6), ("affection", 0.8), ("contentment", 0.7)],

        # Creative states
        "creative_block": [("frustration", 0.7), ("self_doubt", 0.6), ("boredom", 0.5), ("impatience", 0.6)],
        "inspired_flow": [("inspiration", 0.8), ("creativity", 0.7), ("joy", 0.6), ("focus", 0.8)],

        # Existential states
        "existential_crisis": [("existential_anxiety", 0.8), ("meaninglessness", 0.7), ("despair", 0.6), ("confusion", 0.7)],
        "spiritual_awakening": [("transcendence", 0.8), ("awe", 0.7), ("purpose", 0.8), ("universal_love", 0.6)],
    }

    neutral_value: float
    emotions: dict[str, float] = field(init=False)
    emotion_combinations: dict[str, float] = field(init=False)
    dynamic_emotion_combinations: dict[str, float] = field(init=False)
    personality_traits: dict[str, float] = field(init=False)
    emotional_memory: list[dict[str, Any]] = field(init=False)
    decay: EmotionDecay = field(init=False)

    def __post_init__(self) -> None:
        self.decay = EmotionDecay(self.neutral_value)
        self.emotions = {name: self.neutral_value for name in self.BASE_EMOTIONS}
        self.emotion_combinations = {name: self.neutral_value for name in self.EMOTION_COMBINATIONS.keys()}
        self.dynamic_emotion_combinations = {}
        self.emotional_memory = []
        self.personality_traits = {
            "aggressive": self.neutral_value,
            "curious": self.neutral_value,
            "cautious": self.neutral_value,
            "strategic": self.neutral_value,
            "persistence": self.neutral_value,
            "empathetic": self.neutral_value,
            "expressive": self.neutral_value,
            "independent": self.neutral_value,
            "creative": self.neutral_value,
            "intuitive": self.neutral_value,
            "analytical": self.neutral_value,
            "spiritual": self.neutral_value,
            "social": self.neutral_value,
            "solitary": self.neutral_value,
            "ambitious": self.neutral_value,
            "content": self.neutral_value,
            "optimistic": self.neutral_value,
            "realistic": self.neutral_value,
            "free_spirited": self.neutral_value,
            "disciplined": self.neutral_value,
        }

    def update(
        self,
        state: dict[str, Any],
        result: dict[str, Any] | None = None,
        memory_feedback: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._apply_state_triggers(state)
        self._apply_result_triggers(result or {})
        self._apply_memory_feedback(memory_feedback or {})
        self._apply_emotion_combinations()
        self._apply_decay()
        self._update_personality_traits()
        self._record_emotional_memory(state, result)
        return self.snapshot()

    def _apply_emotion_combinations(self) -> None:
        """Apply emotion combinations based on current emotional state."""
        for combo_name, components in self.EMOTION_COMBINATIONS.items():
            # Calculate combination strength based on component emotions
            total_strength = 0.0
            total_weight = 0.0

            for emotion_name, weight in components:
                if emotion_name in self.emotions:
                    total_strength += self.emotions[emotion_name] * weight
                    total_weight += weight

            if total_weight > 0:
                combination_value = total_strength / total_weight
                # Apply decay to prevent combinations from dominating
                current_value = self.emotion_combinations[combo_name]
                self.emotion_combinations[combo_name] = self._clamp(
                    current_value + (combination_value - current_value) * 0.3
                )

                # Feed back combination effects to base emotions
                self._apply_combination_feedback(combo_name, combination_value)
        self._apply_dynamic_emotion_combinations()

    def _apply_dynamic_emotion_combinations(self) -> None:
        active_emotions = sorted(
            [
                (name, value)
                for name, value in self.emotions.items()
                if value > self.neutral_value + 0.08
            ],
            key=lambda item: item[1],
            reverse=True,
        )[:6]

        dynamic_combos: dict[str, float] = {}
        if len(active_emotions) < 2:
            self.dynamic_emotion_combinations = dynamic_combos
            return

        emotion_values = {name: value for name, value in active_emotions}
        candidate_groups = []
        for size in (2, 3):
            for group in itertools.combinations(emotion_values.keys(), size):
                average_strength = round(sum(emotion_values[name] for name in group) / size, 3)
                candidate_groups.append((group, average_strength))

        candidate_groups.sort(key=lambda item: item[1], reverse=True)
        for group, strength in candidate_groups[:8]:
            if strength <= self.neutral_value + 0.05:
                continue
            combo_key = "+".join(group)
            dynamic_combos[combo_key] = self._clamp(strength)
            self._apply_dynamic_combination_feedback(group, dynamic_combos[combo_key])

        self.dynamic_emotion_combinations = dynamic_combos

    def _apply_dynamic_combination_feedback(self, group: tuple[str, ...], strength: float) -> None:
        for emotion_name in group:
            if emotion_name in self.emotions:
                self.emotions[emotion_name] = self._clamp(
                    self.emotions[emotion_name] + 0.02 * strength
                )

    def _apply_combination_feedback(self, combo_name: str, strength: float) -> None:
        """Apply feedback from emotion combinations to base emotions."""
        feedback_map = {
            "depression": [("sadness", 0.1), ("fatigue", 0.05), ("self_doubt", 0.08)],
            "anxiety": [("fear", 0.08), ("restlessness", 0.06), ("focus", -0.05)],
            "flow_state": [("focus", 0.1), ("satisfaction", 0.08), ("joy", 0.05)],
            "creative_block": [("frustration", 0.08), ("boredom", 0.06)],
            "existential_crisis": [("existential_anxiety", 0.1), ("confusion", 0.05)],
            "spiritual_awakening": [("transcendence", 0.08), ("purpose", 0.1), ("awe", 0.05)],
        }

        if combo_name in feedback_map:
            for emotion_name, adjustment in feedback_map[combo_name]:
                if emotion_name in self.emotions:
                    self.emotions[emotion_name] = self._clamp(
                        self.emotions[emotion_name] + adjustment * strength
                    )

    def _record_emotional_memory(self, state: dict[str, Any], result: dict[str, Any] | None) -> None:
        """Record significant emotional states for learning."""
        significant_emotions = {
            name: value for name, value in self.emotions.items()
            if abs(value - self.neutral_value) > 0.3  # Only record strong emotions
        }

        if significant_emotions:
            memory_entry = {
                "timestamp": state.get("timestamp", 0),
                "emotions": significant_emotions,
                "combinations": {
                    name: value for name, value in self.emotion_combinations.items()
                    if value > 0.6
                },
                "dynamic_combinations": {
                    name: value for name, value in self.dynamic_emotion_combinations.items()
                    if value > 0.6
                },
                "context": {
                    "threat_level": state.get("threat_level", 0),
                    "social_situation": bool(state.get("people")),
                    "mission_type": result.get("mission_type") if result else None,
                    "outcome": result.get("status") if result else None,
                }
            }
            self.emotional_memory.append(memory_entry)

            # Keep only recent memories
            if len(self.emotional_memory) > 50:
                self.emotional_memory = self.emotional_memory[-50:]

    def _apply_state_triggers(self, state: dict[str, Any]) -> None:
        """Apply emotion triggers based on current state with enhanced complexity."""
        appraisal = state.get("appraisal", {})
        entities = state.get("entities", [])

        # Enhanced entity processing
        if entities:
            hostile_count = sum(1 for entity in entities if entity.get("hostility", 0.0) > 0.55)
            social_count = sum(1 for entity in entities if entity.get("type") in {"person", "npc", "villager"})
            unknown_count = sum(1 for entity in entities if entity.get("familiarity", 0.5) < 0.3)

            # Basic threat responses
            self.emotions["anger"] = self._clamp(self.emotions["anger"] + 0.06 + (0.02 * hostile_count))
            self.emotions["fear"] = self._clamp(self.emotions["fear"] + 0.05 + (0.02 * hostile_count))
            self.emotions["focus"] = self._clamp(self.emotions["focus"] + 0.05)
            self.emotions["anticipation"] = self._clamp(self.emotions["anticipation"] + 0.03)
            self.emotions["calm"] = self._clamp(self.emotions["calm"] - 0.04)

            # Social emotions
            self.emotions["trust"] = self._clamp(self.emotions["trust"] + min(0.03 * social_count, 0.08))
            self.emotions["intimacy_craving"] = self._clamp(self.emotions["intimacy_craving"] + 0.02 * social_count)
            self.emotions["species_solidarity"] = self._clamp(self.emotions["species_solidarity"] + 0.01 * social_count)

            # Mystery and curiosity for unknown entities
            self.emotions["mystery_intrigue"] = self._clamp(self.emotions["mystery_intrigue"] + 0.03 * unknown_count)
            self.emotions["intellectual_curiosity"] = self._clamp(self.emotions["intellectual_curiosity"] + 0.02 * unknown_count)

        else:
            # Solitude emotions
            self.emotions["calm"] = self._clamp(self.emotions["calm"] + 0.05)
            self.emotions["curiosity"] = self._clamp(self.emotions["curiosity"] + 0.02)
            self.emotions["serenity"] = self._clamp(self.emotions["serenity"] + 0.04)
            self.emotions["solitude_need"] = self._clamp(self.emotions["solitude_need"] + 0.03)
            self.emotions["mindfulness_peace"] = self._clamp(self.emotions["mindfulness_peace"] + 0.02)

        # Time-based emotions
        if state.get("time") == "night":
            self.emotions["focus"] = self._clamp(self.emotions["focus"] + 0.03)
            self.emotions["fatigue"] = self._clamp(self.emotions["fatigue"] + 0.04)
            self.emotions["fear"] = self._clamp(self.emotions["fear"] + 0.03)
            self.emotions["existential_anxiety"] = self._clamp(self.emotions["existential_anxiety"] + 0.02)
            self.emotions["cosmic_wonder"] = self._clamp(self.emotions["cosmic_wonder"] + 0.03)

        # Item interaction emotions
        if state.get("items"):
            self.emotions["curiosity"] = self._clamp(self.emotions["curiosity"] + 0.04)
            self.emotions["wonder"] = self._clamp(self.emotions["wonder"] + 0.03)
            self.emotions["possibility_excitement"] = self._clamp(self.emotions["possibility_excitement"] + 0.02)
            self.emotions["innovation_excitement"] = self._clamp(self.emotions["innovation_excitement"] + 0.02)
            self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.05)
            self.emotions["intellectual_curiosity"] = self._clamp(self.emotions["intellectual_curiosity"] + 0.03)
            self.emotions["planning"] = self._clamp(self.emotions["planning"] + 0.03)

        # Idle state emotions
        if state.get("status") == "idle":
            self.emotions["fatigue"] = self._clamp(self.emotions["fatigue"] + 0.02)
            self.emotions["boredom"] = self._clamp(self.emotions["boredom"] + 0.04)
            self.emotions["mind_wandering"] = self._clamp(self.emotions["mind_wandering"] + 0.03)
            self.emotions["stagnation_boredom"] = self._clamp(self.emotions["stagnation_boredom"] + 0.02)
            self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.04)
            self.emotions["curiosity"] = self._clamp(self.emotions["curiosity"] + 0.02)

        # Social presence emotions
        people = state.get("people", [])
        if people:
            self.emotions["loneliness"] = self._clamp(self.emotions["loneliness"] - 0.05)
            self.emotions["affection"] = self._clamp(self.emotions["affection"] + 0.03)
            self.emotions["compassion"] = self._clamp(self.emotions["compassion"] + 0.03)
            self.emotions["trust"] = self._clamp(self.emotions["trust"] + 0.03)
            self.emotions["belonging_warmth"] = self._clamp(self.emotions["belonging_warmth"] + 0.04)
            self.emotions["connection_longing"] = self._clamp(self.emotions["connection_longing"] - 0.03)

            # Relationship quality assessment
            relationship_quality = sum(person.get("relationship_quality", 0.5) for person in people) / len(people)
            if relationship_quality > 0.7:
                self.emotions["romantic_love"] = self._clamp(self.emotions["romantic_love"] + 0.02)
                self.emotions["familial_love"] = self._clamp(self.emotions["familial_love"] + 0.02)
            elif relationship_quality < 0.3:
                self.emotions["resentment"] = self._clamp(self.emotions["resentment"] + 0.02)
                self.emotions["distrust"] = self._clamp(self.emotions["distrust"] + 0.03)
        else:
            self.emotions["loneliness"] = self._clamp(self.emotions["loneliness"] + 0.04)
            self.emotions["isolation_pain"] = self._clamp(self.emotions["isolation_pain"] + 0.02)
            self.emotions["connection_longing"] = self._clamp(self.emotions["connection_longing"] + 0.03)

        # Weather emotions
        weather = state.get("weather")
        weather_name = weather.get("condition") if isinstance(weather, dict) else weather
        if weather_name in {"rain", "storm"}:
            self.emotions["sadness"] = self._clamp(self.emotions["sadness"] + 0.03)
            self.emotions["nostalgia"] = self._clamp(self.emotions["nostalgia"] + 0.02)
            self.emotions["bittersweet_memory"] = self._clamp(self.emotions["bittersweet_memory"] + 0.02)
            self.emotions["environmental_concern"] = self._clamp(self.emotions["environmental_concern"] + 0.01)
        elif weather_name in {"sunny", "clear"}:
            self.emotions["joy"] = self._clamp(self.emotions["joy"] + 0.02)
            self.emotions["optimism"] = self._clamp(self.emotions["optimism"] + 0.03)
            self.emotions["nature_awe"] = self._clamp(self.emotions["nature_awe"] + 0.02)

        # Threat level emotions
        threat_level = float(state.get("threat_level", 0.0))
        if threat_level > 0.6:
            self.emotions["fear"] = self._clamp(self.emotions["fear"] + 0.06)
            self.emotions["determination"] = self._clamp(self.emotions["determination"] + 0.04)
            self.emotions["hurt"] = self._clamp(self.emotions["hurt"] + 0.02)
            self.emotions["powerlessness_rage"] = self._clamp(self.emotions["powerlessness_rage"] + 0.03)
            self.emotions["self_preservation_instinct"] = self._clamp(self.emotions["self_preservation_instinct"] + 0.04)

        # Novelty and discovery emotions
        if state.get("novelty_score", 0.0) > 0.55:
            self.emotions["awe"] = self._clamp(self.emotions["awe"] + 0.04)
            self.emotions["curiosity"] = self._clamp(self.emotions["curiosity"] + 0.03)
            self.emotions["wonder"] = self._clamp(self.emotions["wonder"] + 0.03)
            self.emotions["discovery_delight"] = self._clamp(self.emotions["discovery_delight"] + 0.04)
            self.emotions["epiphany"] = self._clamp(self.emotions["epiphany"] + 0.02)
            self.emotions["revelation_ecstasy"] = self._clamp(self.emotions["revelation_ecstasy"] + 0.01)

        # Appraisal-based emotions
        if appraisal:
            self.emotions["curiosity"] = self._clamp(
                self.emotions["curiosity"] + float(appraisal.get("novelty", 0.0)) * 0.05
            )
            self.emotions["knowledge_thirst"] = self._clamp(
                self.emotions["knowledge_thirst"] + float(appraisal.get("novelty", 0.0)) * 0.04
            )
            self.emotions["planning"] = self._clamp(
                self.emotions["planning"] + float(appraisal.get("control", 0.5)) * 0.02
            )
            self.emotions["confidence"] = self._clamp(
                self.emotions["confidence"] + (float(appraisal.get("control", 0.5)) - 0.5) * 0.08
            )
            self.emotions["confusion"] = self._clamp(
                self.emotions["confusion"] + max(0.0, 0.6 - float(appraisal.get("certainty", 0.5))) * 0.08
            )
            self.emotions["certainty"] = self._clamp(
                self.emotions["certainty"] + min(float(appraisal.get("certainty", 0.5)), 0.8) * 0.06
            )
            self.emotions["compassion"] = self._clamp(
                self.emotions["compassion"] + float(appraisal.get("social_meaning", 0.0)) * 0.04
            )
            self.emotions["moral_outrage"] = self._clamp(
                self.emotions["moral_outrage"] + float(appraisal.get("ethical_violation", 0.0)) * 0.06
            )
            self.emotions["justice_sense"] = self._clamp(
                self.emotions["justice_sense"] + float(appraisal.get("fairness", 0.0)) * 0.04
            )
            self.emotions["planning"] = self._clamp(
                self.emotions["planning"]
                + float(appraisal.get("control", 0.5)) * 0.04
                + float(appraisal.get("novelty", 0.0)) * 0.03
            )
            self.emotions["foresight"] = self._clamp(
                self.emotions["foresight"] + float(appraisal.get("certainty", 0.5)) * 0.02
            )

        # Environmental and contextual emotions
        if state.get("location_type") == "nature":
            self.emotions["nature_awe"] = self._clamp(self.emotions["nature_awe"] + 0.03)
            self.emotions["earth_connection"] = self._clamp(self.emotions["earth_connection"] + 0.02)
            self.emotions["harmony_bliss"] = self._clamp(self.emotions["harmony_bliss"] + 0.02)
        elif state.get("location_type") == "urban":
            self.emotions["urban_alienation"] = self._clamp(self.emotions["urban_alienation"] + 0.02)
            self.emotions["tech_fascination"] = self._clamp(self.emotions["tech_fascination"] + 0.01)
            self.emotions["discordance_irritation"] = self._clamp(self.emotions["discordance_irritation"] + 0.01)

        # Time perception emotions
        if state.get("time_pressure", 0.0) > 0.7:
            self.emotions["urgency"] = self._clamp(self.emotions["urgency"] + 0.04)
            self.emotions["impatience"] = self._clamp(self.emotions["impatience"] + 0.03)
            self.emotions["stress"] = self._clamp(self.emotions["stress"] + 0.02)
        elif state.get("time_pressure", 0.0) < 0.3:
            self.emotions["patience"] = self._clamp(self.emotions["patience"] + 0.02)
            self.emotions["timelessness"] = self._clamp(self.emotions["timelessness"] + 0.03)
            self.emotions["mindfulness_peace"] = self._clamp(self.emotions["mindfulness_peace"] + 0.02)

    def _apply_result_triggers(self, result: dict[str, Any]) -> None:
        """Apply emotion triggers based on action results with enhanced complexity."""
        reward = float(result.get("reward", 0))
        status = result.get("status")
        mission_type = result.get("mission_type", "")

        if reward > 0 or status == "success":
            # Positive outcome emotions
            self.emotions["confidence"] = self._clamp(self.emotions["confidence"] + 0.04)
            self.emotions["calm"] = self._clamp(self.emotions["calm"] + 0.02)
            self.emotions["regret"] = self._clamp(self.emotions["regret"] - 0.03)
            self.emotions["joy"] = self._clamp(self.emotions["joy"] + 0.04)
            self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.02)
            self.emotions["learning_joy"] = self._clamp(self.emotions["learning_joy"] + 0.02)
            self.emotions["hope"] = self._clamp(self.emotions["hope"] + 0.03)
            self.emotions["gratitude"] = self._clamp(self.emotions["gratitude"] + 0.02)
            self.emotions["relief"] = self._clamp(self.emotions["relief"] + 0.02)
            self.emotions["pride"] = self._clamp(self.emotions["pride"] + 0.02)
            self.emotions["boredom"] = self._clamp(self.emotions["boredom"] - 0.03)
            self.emotions["desire"] = self._clamp(self.emotions["desire"] + 0.02)

            # Mission-specific success emotions
            if mission_type == "creative_thinking":
                self.emotions["inspiration"] = self._clamp(self.emotions["inspiration"] + 0.05)
                self.emotions["creativity"] = self._clamp(self.emotions["creativity"] + 0.04)
                self.emotions["artistic_flow"] = self._clamp(self.emotions["artistic_flow"] + 0.03)
                self.emotions["originality_pride"] = self._clamp(self.emotions["originality_pride"] + 0.04)
            elif mission_type == "social":
                self.emotions["belonging_warmth"] = self._clamp(self.emotions["belonging_warmth"] + 0.04)
                self.emotions["trust"] = self._clamp(self.emotions["trust"] + 0.03)
                self.emotions["connection_longing"] = self._clamp(self.emotions["connection_longing"] - 0.02)
            elif mission_type == "learning":
                self.emotions["intellectual_curiosity"] = self._clamp(self.emotions["intellectual_curiosity"] + 0.03)
                self.emotions["learning_joy"] = self._clamp(self.emotions["learning_joy"] + 0.04)
                self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.02)
            elif mission_type == "exploration":
                self.emotions["discovery_delight"] = self._clamp(self.emotions["discovery_delight"] + 0.05)
                self.emotions["awe"] = self._clamp(self.emotions["awe"] + 0.03)
                self.emotions["wonder"] = self._clamp(self.emotions["wonder"] + 0.03)

            # Achievement emotions
            self.emotions["accomplishment"] = self._clamp(self.emotions["accomplishment"] + 0.04)
            self.emotions["self_confidence"] = self._clamp(self.emotions["self_confidence"] + 0.03)
            self.emotions["motivation"] = self._clamp(self.emotions["motivation"] + 0.02)

        if reward < 0 or status == "failed":
            # Negative outcome emotions
            self.emotions["regret"] = self._clamp(self.emotions["regret"] + 0.07)
            self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.03)
            self.emotions["planning"] = self._clamp(self.emotions["planning"] + 0.02)
            self.emotions["frustration"] = self._clamp(self.emotions["frustration"] + 0.06)
            self.emotions["confidence"] = self._clamp(self.emotions["confidence"] - 0.05)
            self.emotions["sadness"] = self._clamp(self.emotions["sadness"] + 0.05)
            self.emotions["hurt"] = self._clamp(self.emotions["hurt"] + 0.05)
            self.emotions["shame"] = self._clamp(self.emotions["shame"] + 0.03)
            self.emotions["guilt"] = self._clamp(self.emotions["guilt"] + 0.03)
            self.emotions["hope"] = self._clamp(self.emotions["hope"] - 0.05)
            self.emotions["hate"] = self._clamp(self.emotions["hate"] + 0.02)

            # Mission-specific failure emotions
            if mission_type == "creative_thinking":
                self.emotions["creativity_block"] = self._clamp(self.emotions["creativity_block"] + 0.04)
                self.emotions["self_doubt"] = self._clamp(self.emotions["self_doubt"] + 0.03)
                self.emotions["frustration"] = self._clamp(self.emotions["frustration"] + 0.02)
            elif mission_type == "social":
                self.emotions["isolation_pain"] = self._clamp(self.emotions["isolation_pain"] + 0.03)
                self.emotions["distrust"] = self._clamp(self.emotions["distrust"] + 0.04)
                self.emotions["resentment"] = self._clamp(self.emotions["resentment"] + 0.02)
            elif mission_type == "learning":
                self.emotions["ignorance_frustration"] = self._clamp(self.emotions["ignorance_frustration"] + 0.03)
                self.emotions["confusion"] = self._clamp(self.emotions["confusion"] + 0.02)

            # Failure emotions
            self.emotions["failure"] = self._clamp(self.emotions["failure"] + 0.04)
            self.emotions["self_criticism"] = self._clamp(self.emotions["self_criticism"] + 0.02)
            self.emotions["resignation"] = self._clamp(self.emotions["resignation"] + 0.02)
            self.emotions["knowledge_thirst"] = self._clamp(self.emotions["knowledge_thirst"] + 0.02)

        # Social outcome emotions
        if result.get("social_outcome") == "bonded":
            self.emotions["love"] = self._clamp(self.emotions["love"] + 0.04)
            self.emotions["trust"] = self._clamp(self.emotions["trust"] + 0.06)
            self.emotions["loyalty"] = self._clamp(self.emotions["loyalty"] + 0.03)
            self.emotions["belonging_warmth"] = self._clamp(self.emotions["belonging_warmth"] + 0.04)
        if result.get("social_outcome") == "betrayed":
            self.emotions["hate"] = self._clamp(self.emotions["hate"] + 0.04)
            self.emotions["jealousy"] = self._clamp(self.emotions["jealousy"] + 0.03)
            self.emotions["revenge"] = self._clamp(self.emotions["revenge"] + 0.02)
            self.emotions["distrust"] = self._clamp(self.emotions["distrust"] + 0.05)

        # Learning outcome emotions
        if result.get("learning_outcome") == "epiphany":
            self.emotions["epiphany"] = self._clamp(self.emotions["epiphany"] + 0.06)
            self.emotions["revelation_ecstasy"] = self._clamp(self.emotions["revelation_ecstasy"] + 0.04)
            self.emotions["wisdom_contentment"] = self._clamp(self.emotions["wisdom_contentment"] + 0.03)
        if result.get("learning_outcome") == "confusion":
            self.emotions["confusion"] = self._clamp(self.emotions["confusion"] + 0.04)
            self.emotions["doubt"] = self._clamp(self.emotions["doubt"] + 0.03)
            self.emotions["frustration"] = self._clamp(self.emotions["frustration"] + 0.02)

        # Creative outcome emotions
        if result.get("creative_outcome") == "inspired":
            self.emotions["inspired_flow"] = self._clamp(self.emotions["inspired_flow"] + 0.05)
            self.emotions["imaginative_bliss"] = self._clamp(self.emotions["imaginative_bliss"] + 0.04)
            self.emotions["creativity"] = self._clamp(self.emotions["creativity"] + 0.03)
        if result.get("creative_outcome") == "blocked":
            self.emotions["creativity_block"] = self._clamp(self.emotions["creativity_block"] + 0.04)
            self.emotions["frustration"] = self._clamp(self.emotions["frustration"] + 0.03)

        # Work satisfaction emotions
        if result.get("work_satisfaction", 0.5) > 0.7:
            self.emotions["work_satisfaction"] = self._clamp(self.emotions["work_satisfaction"] + 0.04)
            self.emotions["purposeful_drive"] = self._clamp(self.emotions["purposeful_drive"] + 0.03)
            self.emotions["craftsmanship_pride"] = self._clamp(self.emotions["craftsmanship_pride"] + 0.02)
        elif result.get("work_satisfaction", 0.5) < 0.3:
            self.emotions["burnout_exhaustion"] = self._clamp(self.emotions["burnout_exhaustion"] + 0.04)
            self.emotions["meaningless_labor"] = self._clamp(self.emotions["meaningless_labor"] + 0.03)

    def _apply_memory_feedback(self, memory_feedback: dict[str, Any]) -> None:
        """Apply emotion adjustments based on memory patterns with enhanced complexity."""
        repeated_failures = int(memory_feedback.get("repeated_failures", 0))
        repeated_successes = int(memory_feedback.get("repeated_successes", 0))
        social_patterns = memory_feedback.get("social_patterns", {})
        learning_patterns = memory_feedback.get("learning_patterns", {})
        creative_patterns = memory_feedback.get("creative_patterns", {})

        # Failure pattern emotions
        if repeated_failures:
            self.emotions["frustration"] = self._clamp(
                self.emotions["frustration"] + min(0.04 * repeated_failures, 0.2)
            )
            self.emotions["regret"] = self._clamp(
                self.emotions["regret"] + min(0.03 * repeated_failures, 0.15)
            )
            self.emotions["sadness"] = self._clamp(
                self.emotions["sadness"] + min(0.025 * repeated_failures, 0.12)
            )
            self.emotions["determination"] = self._clamp(
                self.emotions["determination"] + min(0.02 * repeated_failures, 0.08)
            )
            self.emotions["self_doubt"] = self._clamp(
                self.emotions["self_doubt"] + min(0.02 * repeated_failures, 0.1)
            )
            self.emotions["resignation"] = self._clamp(
                self.emotions["resignation"] + min(0.015 * repeated_failures, 0.07)
            )
            self.emotions["failure"] = self._clamp(
                self.emotions["failure"] + min(0.02 * repeated_failures, 0.1)
            )
            self.emotions["planning"] = self._clamp(
                self.emotions["planning"] + min(0.02 * repeated_failures, 0.1)
            )
            self.emotions["foresight"] = self._clamp(
                self.emotions["foresight"] + min(0.015 * repeated_failures, 0.08)
            )

        # Success pattern emotions
        if repeated_successes:
            self.emotions["confidence"] = self._clamp(
                self.emotions["confidence"] + min(0.03 * repeated_successes, 0.15)
            )
            self.emotions["focus"] = self._clamp(
                self.emotions["focus"] + min(0.02 * repeated_successes, 0.1)
            )
            self.emotions["resilience"] = self._clamp(
                self.emotions["resilience"] + min(0.02 * repeated_successes, 0.08)
            )
            self.emotions["hope"] = self._clamp(
                self.emotions["hope"] + min(0.02 * repeated_successes, 0.08)
            )
            self.emotions["self_confidence"] = self._clamp(
                self.emotions["self_confidence"] + min(0.02 * repeated_successes, 0.1)
            )
            self.emotions["knowledge_thirst"] = self._clamp(
                self.emotions["knowledge_thirst"] + min(0.015 * repeated_successes, 0.06)
            )
            self.emotions["accomplishment"] = self._clamp(
                self.emotions["accomplishment"] + min(0.015 * repeated_successes, 0.07)
            )

        # Social pattern emotions
        if social_patterns.get("betrayals", 0) > 0:
            self.emotions["distrust"] = self._clamp(
                self.emotions["distrust"] + min(0.03 * social_patterns["betrayals"], 0.15)
            )
            self.emotions["resentment"] = self._clamp(
                self.emotions["resentment"] + min(0.02 * social_patterns["betrayals"], 0.1)
            )
            self.emotions["cynicism"] = self._clamp(
                self.emotions["cynicism"] + min(0.02 * social_patterns["betrayals"], 0.08)
            )

        if social_patterns.get("bonds", 0) > 0:
            self.emotions["trust"] = self._clamp(
                self.emotions["trust"] + min(0.02 * social_patterns["bonds"], 0.1)
            )
            self.emotions["loyalty"] = self._clamp(
                self.emotions["loyalty"] + min(0.015 * social_patterns["bonds"], 0.07)
            )
            self.emotions["belonging_warmth"] = self._clamp(
                self.emotions["belonging_warmth"] + min(0.02 * social_patterns["bonds"], 0.08)
            )

        # Learning pattern emotions
        if learning_patterns.get("epiphanies", 0) > 0:
            self.emotions["intellectual_curiosity"] = self._clamp(
                self.emotions["intellectual_curiosity"] + min(0.02 * learning_patterns["epiphanies"], 0.1)
            )
            self.emotions["wisdom_contentment"] = self._clamp(
                self.emotions["wisdom_contentment"] + min(0.015 * learning_patterns["epiphanies"], 0.07)
            )
            self.emotions["knowledge_thirst"] = self._clamp(
                self.emotions["knowledge_thirst"] + min(0.02 * learning_patterns["epiphanies"], 0.08)
            )

        if learning_patterns.get("confusions", 0) > 0:
            self.emotions["ignorance_frustration"] = self._clamp(
                self.emotions["ignorance_frustration"] + min(0.02 * learning_patterns["confusions"], 0.1)
            )
            self.emotions["doubt"] = self._clamp(
                self.emotions["doubt"] + min(0.015 * learning_patterns["confusions"], 0.07)
            )

        # Creative pattern emotions
        if creative_patterns.get("inspirations", 0) > 0:
            self.emotions["creativity"] = self._clamp(
                self.emotions["creativity"] + min(0.02 * creative_patterns["inspirations"], 0.1)
            )
            self.emotions["inspired_flow"] = self._clamp(
                self.emotions["inspired_flow"] + min(0.02 * creative_patterns["inspirations"], 0.08)
            )
            self.emotions["imaginative_bliss"] = self._clamp(
                self.emotions["imaginative_bliss"] + min(0.015 * creative_patterns["inspirations"], 0.07)
            )

        if creative_patterns.get("blocks", 0) > 0:
            self.emotions["creativity_block"] = self._clamp(
                self.emotions["creativity_block"] + min(0.02 * creative_patterns["blocks"], 0.1)
            )
            self.emotions["frustration"] = self._clamp(
                self.emotions["frustration"] + min(0.015 * creative_patterns["blocks"], 0.07)
            )

        # Work pattern emotions
        if memory_feedback.get("work_patterns", {}).get("burnout", 0) > 0:
            self.emotions["burnout_exhaustion"] = self._clamp(
                self.emotions["burnout_exhaustion"] + min(0.03 * memory_feedback["work_patterns"]["burnout"], 0.15)
            )
            self.emotions["meaningless_labor"] = self._clamp(
                self.emotions["meaningless_labor"] + min(0.02 * memory_feedback["work_patterns"]["burnout"], 0.1)
            )

        if memory_feedback.get("work_patterns", {}).get("satisfaction", 0) > 0:
            self.emotions["work_satisfaction"] = self._clamp(
                self.emotions["work_satisfaction"] + min(0.02 * memory_feedback["work_patterns"]["satisfaction"], 0.1)
            )
            self.emotions["purposeful_drive"] = self._clamp(
                self.emotions["purposeful_drive"] + min(0.02 * memory_feedback["work_patterns"]["satisfaction"], 0.08)
            )

    def _apply_decay(self) -> None:
        for name, value in list(self.emotions.items()):
            self.emotions[name] = self._clamp(self.decay.apply(value))

    def _update_personality_traits(self) -> None:
        """Update personality traits based on emotional patterns with enhanced complexity."""
        self.personality_traits["aggressive"] = self._trait_blend(
            self.personality_traits["aggressive"],
            (self.emotions["anger"] + self.emotions["confidence"] + self.emotions["determination"]) / 3,
        )
        self.personality_traits["curious"] = self._trait_blend(
            self.personality_traits["curious"],
            (self.emotions["curiosity"] + self.emotions["wonder"] + self.emotions["awe"] + self.emotions["intellectual_curiosity"]) / 4,
        )
        self.personality_traits["cautious"] = self._trait_blend(
            self.personality_traits["cautious"],
            (self.emotions["regret"] + self.emotions["frustration"] + self.emotions["fear"] + self.emotions["self_doubt"]) / 4,
        )
        self.personality_traits["strategic"] = self._trait_blend(
            self.personality_traits["strategic"],
            (self.emotions["focus"] + self.emotions["calm"] + self.emotions["planning"] + self.emotions["foresight"]) / 4,
        )
        self.personality_traits["persistence"] = self._trait_blend(
            self.personality_traits["persistence"],
            (self.emotions["determination"] + self.emotions["resilience"] + self.emotions["patience"]) / 3,
        )
        self.personality_traits["empathetic"] = self._trait_blend(
            self.personality_traits["empathetic"],
            (self.emotions["compassion"] + self.emotions["affection"] + self.emotions["trust"] + self.emotions["belonging_warmth"]) / 4,
        )
        self.personality_traits["expressive"] = self._trait_blend(
            self.personality_traits["expressive"],
            (self.emotions["joy"] + self.emotions["sadness"] + self.emotions["wonder"] + self.emotions["inspiration"]) / 4,
        )
        self.personality_traits["independent"] = self._trait_blend(
            self.personality_traits["independent"],
            (self.emotions["confidence"] + self.emotions["desire"] + self.emotions["determination"] + self.emotions["solitude_need"]) / 4,
        )
        self.personality_traits["creative"] = self._trait_blend(
            self.personality_traits["creative"],
            (self.emotions["creativity"] + self.emotions["inspiration"] + self.emotions["imaginative_bliss"] + self.emotions["originality_pride"]) / 4,
        )
        self.personality_traits["intuitive"] = self._trait_blend(
            self.personality_traits["intuitive"],
            (self.emotions["intuition"] + self.emotions["gut_feeling"] + self.emotions["instinct"] + self.emotions["sixth_sense"]) / 4,
        )
        self.personality_traits["analytical"] = self._trait_blend(
            self.personality_traits["analytical"],
            (self.emotions["focus"] + self.emotions["logic"] + self.emotions["reasoning"] + self.emotions["intellectual_curiosity"]) / 4,
        )
        self.personality_traits["spiritual"] = self._trait_blend(
            self.personality_traits["spiritual"],
            (self.emotions["transcendence"] + self.emotions["cosmic_wonder"] + self.emotions["purpose"] + self.emotions["harmony_bliss"]) / 4,
        )
        self.personality_traits["social"] = self._trait_blend(
            self.personality_traits["social"],
            (self.emotions["belonging_warmth"] + self.emotions["connection_longing"] + self.emotions["species_solidarity"] + self.emotions["trust"]) / 4,
        )
        self.personality_traits["solitary"] = self._trait_blend(
            self.personality_traits["solitary"],
            (self.emotions["solitude_need"] + self.emotions["mindfulness_peace"] + self.emotions["serenity"] + self.emotions["isolation_pain"]) / 4,
        )
        self.personality_traits["ambitious"] = self._trait_blend(
            self.personality_traits["ambitious"],
            (self.emotions["purposeful_drive"] + self.emotions["motivation"] + self.emotions["accomplishment"] + self.emotions["craftsmanship_pride"]) / 4,
        )
        self.personality_traits["content"] = self._trait_blend(
            self.personality_traits["content"],
            (self.emotions["satisfaction"] + self.emotions["gratitude"] + self.emotions["wisdom_contentment"] + self.emotions["harmony_bliss"]) / 4,
        )
        self.personality_traits["optimistic"] = self._trait_blend(
            self.personality_traits["optimistic"],
            (self.emotions["hope"] + self.emotions["optimism"] + self.emotions["joy"] + self.emotions["relief"]) / 4,
        )
        self.personality_traits["realistic"] = self._trait_blend(
            self.personality_traits["realistic"],
            (self.emotions["certainty"] + self.emotions["logic"] + self.emotions["reasoning"] + self.emotions["pragmatism"]) / 4,
        )
        self.personality_traits["free_spirited"] = self._trait_blend(
            self.personality_traits["free_spirited"],
            (self.emotions["freedom"] + self.emotions["spontaneity"] + self.emotions["adventure"] + self.emotions["possibility_excitement"]) / 4,
        )
        self.personality_traits["disciplined"] = self._trait_blend(
            self.personality_traits["disciplined"],
            (self.emotions["focus"] + self.emotions["determination"] + self.emotions["patience"] + self.emotions["craftsmanship_pride"]) / 4,
        )

    def snapshot(self) -> dict[str, Any]:
        return {
            "emotions": dict(self.emotions),
            "personality_traits": dict(self.personality_traits),
            "dominant_state": self._dominant_state(),
            "top_feelings": self._top_feelings(),
            "emotion_groups": self._emotion_groups(),
            "emotion_combinations": dict(self.emotion_combinations),
            "dynamic_emotion_combinations": dict(self.dynamic_emotion_combinations),
            "emotional_pressure": round(
                sum(abs(value - self.neutral_value) for value in self.emotions.values()) / len(self.emotions), 3
            ),
        }

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {}
        if path.exists():
            payload = json.loads(path.read_text(encoding="utf-8"))
        payload.update(
            {
                "emotions": self.emotions,
                "personality_traits": self.personality_traits,
                "dominant_state": self._dominant_state(),
            }
        )
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self, path: Path) -> None:
        if not path.exists():
            return
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return
        for name, value in payload.get("emotions", {}).items():
            if name in self.emotions:
                self.emotions[name] = self._clamp(float(value))
        for name, value in payload.get("personality_traits", {}).items():
            if name in self.personality_traits:
                self.personality_traits[name] = self._clamp(float(value))

    def _dominant_state(self) -> str:
        top = self._top_feelings()
        if not top:
            return "calm dominant"
        lead = top[0]
        if lead in {"anger", "hate", "jealousy"}:
            return "anger dominant"
        if lead in {"regret", "sadness", "shame", "guilt", "hurt"}:
            return "regret dominant"
        if lead in {"fear", "confusion"}:
            return "fear dominant"
        if lead in {"love", "affection", "compassion", "trust"}:
            return "connection dominant"
        if lead in {"joy", "hope", "gratitude", "amusement"}:
            return "joy dominant"
        if lead in {"curiosity", "wonder", "awe", "anticipation"}:
            return "curiosity dominant"
        if self.emotions["calm"] >= 0.48:
            return "calm mixed emotions"
        return "calm dominant"

    def _top_feelings(self) -> list[str]:
        ranked = sorted(
            self.emotions.items(),
            key=lambda item: (item[1] - self.neutral_value, item[1]),
            reverse=True,
        )
        return [name for name, value in ranked[:5] if value > self.neutral_value + 0.03]

    def _emotion_groups(self) -> dict[str, float]:
        """Calculate emotion group averages with comprehensive categorization."""
        return {
            # Core emotional states
            "threat": self._average(["anger", "fear", "frustration", "hurt", "hate", "powerlessness_rage", "self_preservation_instinct"]),
            "warmth": self._average(["love", "affection", "trust", "compassion", "gratitude", "belonging_warmth", "loyalty"]),
            "drive": self._average(["desire", "determination", "focus", "confidence", "anticipation", "motivation", "purposeful_drive"]),
            "reflection": self._average(["regret", "nostalgia", "sadness", "wonder", "confusion", "bittersweet_memory", "self_criticism"]),
            "joy": self._average(["joy", "hope", "amusement", "relief", "serenity", "satisfaction", "optimism"]),
            "social_pain": self._average(["loneliness", "jealousy", "shame", "embarrassment", "envy", "isolation_pain", "resentment"]),

            # Cognitive emotions
            "curiosity": self._average(["curiosity", "intellectual_curiosity", "mystery_intrigue", "discovery_delight", "epiphany"]),
            "creativity": self._average(["creativity", "inspiration", "imaginative_bliss", "originality_pride", "artistic_flow"]),
            "wisdom": self._average(["wisdom_contentment", "learning_joy", "knowledge_thirst", "certainty", "revelation_ecstasy"]),

            # Social emotions
            "connection": self._average(["connection_longing", "species_solidarity", "intimacy_craving", "romantic_love", "familial_love"]),
            "distrust": self._average(["distrust", "cynicism", "revenge", "moral_outrage", "justice_sense"]),

            # Existential emotions
            "existential": self._average(["existential_anxiety", "cosmic_wonder", "transcendence", "purpose", "spiritual_awakening"]),
            "freedom": self._average(["freedom", "spontaneity", "adventure", "possibility_excitement", "innovation_excitement"]),

            # Work and achievement
            "achievement": self._average(["accomplishment", "pride", "craftsmanship_pride", "self_confidence", "work_satisfaction"]),
            "burnout": self._average(["burnout_exhaustion", "meaningless_labor", "stagnation_boredom", "resignation", "fatigue"]),

            # Nature and environment
            "nature": self._average(["nature_awe", "earth_connection", "harmony_bliss", "environmental_concern"]),
            "urban": self._average(["urban_alienation", "tech_fascination", "discordance_irritation"]),

            # Time and perception
            "urgency": self._average(["urgency", "impatience", "stress", "time_pressure"]),
            "timelessness": self._average(["patience", "timelessness", "mindfulness_peace", "serenity"]),

            # Mystery and intuition
            "intuition": self._average(["intuition", "gut_feeling", "instinct", "sixth_sense"]),
            "logic": self._average(["logic", "reasoning", "pragmatism", "analytical"]),

            # Solitude and mind
            "solitude": self._average(["solitude_need", "mind_wandering", "mindfulness_peace"]),
            "mindfulness": self._average(["mindfulness_peace", "serenity", "harmony_bliss", "transcendence"]),
        }

    def _average(self, names: list[str]) -> float:
        return round(sum(self.emotions[name] for name in names) / len(names), 3)

    @staticmethod
    def _trait_blend(current: float, target: float) -> float:
        return max(0.0, min(1.0, round((current * 0.8) + (target * 0.2), 3)))

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, value))
