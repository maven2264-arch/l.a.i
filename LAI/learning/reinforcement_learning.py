"""Minimal reinforcement-style learning tracker."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from LAI.learning.reward_system import RewardSystem


class ReinforcementLearning:
    """Tracks action values from rewards."""

    def __init__(self) -> None:
        self.reward_system = RewardSystem()
        self.action_values: dict[str, int] = defaultdict(int)
        self.context_action_values: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.action_counts: dict[str, int] = defaultdict(int)
        self.context_counts: dict[str, int] = defaultdict(int)
        self.curiosity_level: float = 0.5
        self.seen_contexts: set[str] = set()
        self.meta_learning_strategies: dict[str, float] = {
            "exploration": 0.5,
            "exploitation": 0.4,
            "curiosity_driven": 0.6,
            "context_sensitive": 0.55,
        }
        self.learning_rate_adaptive: float = 0.02
        self.strategy_effectiveness: dict[str, float] = defaultdict(float)
        self.improvement_sequences: list[tuple[str, int]] = []
        self.context_novelty: dict[str, int] = defaultdict(int)
        self.intrinsic_motivation: float = 0.65

    def update(self, state: dict[str, Any], action: dict[str, Any], result: dict[str, Any]) -> int:
        context_key = self._context_key(state)
        reward = self.reward_system.compute(state, action, result)
        action_type = action["type"]
        
        # Meta-learning: track strategy effectiveness
        if action_type in {"study", "refactor_code", "research_deeper", "generate_idea"}:
            self.strategy_effectiveness["curiosity_driven"] = round(
                min(1.0, self.strategy_effectiveness["curiosity_driven"] + 0.015),
                3,
            )
            self.intrinsic_motivation = min(1.0, self.intrinsic_motivation + 0.01)
        
        if context_key not in self.seen_contexts:
            reward += 3
            self.curiosity_level = min(1.0, round(self.curiosity_level + 0.08, 3))
            self.context_novelty[context_key] = 1
            result["curiosity_bonus"] = 3
            self.seen_contexts.add(context_key)
        else:
            self.curiosity_level = max(0.0, round(self.curiosity_level - 0.01, 3))
            self.context_novelty[context_key] += 1
        
        self.action_values[action_type] += reward
        self.context_action_values[context_key][action_type] += reward
        self.action_counts[action_type] += 1
        self.context_counts[context_key] += 1
        
        # Track improvement sequences for meta-analysis
        self.improvement_sequences.append((action_type, reward))
        if len(self.improvement_sequences) > 100:
            self.improvement_sequences.pop(0)
        
        # Adaptive learning rate based on recent success
        recent_reward_avg = sum(r for _, r in self.improvement_sequences[-10:]) / max(1, min(10, len(self.improvement_sequences)))
        if recent_reward_avg > 2:
            self.learning_rate_adaptive = min(0.05, self.learning_rate_adaptive + 0.003)
        else:
            self.learning_rate_adaptive = max(0.01, self.learning_rate_adaptive - 0.002)
        
        result["reward"] = reward
        return reward

    def suggest_actions(self, state: dict[str, Any], limit: int = 3) -> dict[str, float]:
        context_key = self._context_key(state)
        context_values = self.context_action_values.get(context_key, {})
        if not context_values:
            return {}
        adjusted: list[tuple[str, float]] = []
        for action_type, value in context_values.items():
            overuse_penalty = 1.0 + (self.action_counts.get(action_type, 0) * 0.015)
            adjusted.append((action_type, float(value) / overuse_penalty))
        ranked = sorted(adjusted, key=lambda item: item[1], reverse=True)[:limit]
        best_value = float(ranked[0][1]) if ranked else 1.0
        if best_value == 0:
            best_value = 1.0
        return {
            action_type: round(value / best_value, 3)
            for action_type, value in ranked
        }

    def snapshot(self) -> dict[str, Any]:
        total_actions = max(1, sum(self.action_counts.values()))
        learning_efficiency = round(min(1.0, len(self.context_action_values) / total_actions), 3)
        return {
            "action_values": dict(self.action_values),
            "action_counts": dict(self.action_counts),
            "known_contexts": len(self.context_action_values),
            "curiosity_level": self.curiosity_level,
            "learning_efficiency": learning_efficiency,
            "meta_learning_strategies": dict(self.meta_learning_strategies),
            "strategy_effectiveness": dict(self.strategy_effectiveness),
            "learning_rate_adaptive": self.learning_rate_adaptive,
            "intrinsic_motivation": self.intrinsic_motivation,
        }

    def _context_key(self, state: dict[str, Any]) -> str:
        time_of_day = state.get("time", "unknown")
        entity_count = len(state.get("entities", []))
        block_count = len(state.get("blocks", []))
        environment = state.get("environment", "generic")
        social_count = len(state.get("people", []))
        hunger = float(state.get("daily_needs", {}).get("hunger", 0.0))
        threat_bucket = int(float(state.get("threat_level", 0.0)) * 4)
        hunger_bucket = int(hunger * 4)
        return "{0}|e{1}|b{2}|s{3}|t{4}|h{5}|{6}".format(
            time_of_day,
            entity_count,
            block_count,
            social_count,
            threat_bucket,
            hunger_bucket,
            environment,
        )
