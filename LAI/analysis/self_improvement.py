"""Self-improvement and performance analysis."""

from __future__ import annotations

from collections import Counter
from typing import Any


class SelfImprovementAnalyzer:
    """Finds failure loops and inefficient patterns."""

    def analyze(self, memories: list[dict[str, Any]], learning_snapshot: dict[str, Any]) -> dict[str, Any]:
        recent = memories[-12:]
        failures = [memory for memory in recent if float(memory.get("result", {}).get("reward", 0)) < 0]
        failed_actions = Counter(memory.get("action", {}).get("type", "unknown") for memory in failures)
        reward_values = [float(memory.get("result", {}).get("reward", 0.0)) for memory in recent]
        average_reward = sum(reward_values) / len(reward_values) if reward_values else 0.0
        recommendations = []
        if failed_actions:
            action, count = failed_actions.most_common(1)[0]
            recommendations.append("Reduce repeated use of {0} after {1} failures".format(action, count))
        if learning_snapshot.get("known_contexts", 0) < 3:
            recommendations.append("Explore more varied contexts to improve learning coverage")
            recommendations.append("Gather new examples to strengthen your mental map of the world")
        if learning_snapshot.get("known_contexts", 0) < 6:
            recommendations.append("Build a broader knowledge map of unfamiliar situations")
        if learning_snapshot.get("learning_efficiency", 1.0) < 0.18:
            recommendations.append("Focus on deeper learning with fewer, higher-value experiences")
        if learning_snapshot.get("learning_velocity", 1.0) < 0.1:
            recommendations.append("Accelerate knowledge acquisition with more deliberate study and reflection")
        if average_reward < 1.0:
            recommendations.append("Shift toward safer, higher-yield routines until reward stabilizes")
            recommendations.append("Learn from the weakest action loops before repeating them")
        if not recommendations:
            recommendations.append("Current strategy looks stable; continue monitoring for drift")
        weakest_action = failed_actions.most_common(1)[0][0] if failed_actions else None
        repair_plan = []
        if weakest_action:
            repair_plan.extend(
                [
                    "monitor more examples of {0}".format(weakest_action),
                    "re-rank alternatives before repeating {0}".format(weakest_action),
                    "retry with smaller execution horizon after failure",
                ]
            )
        else:
            repair_plan.extend(
                [
                    "monitor for drift",
                    "expand context coverage",
                    "preserve stable behavior until a weak spot appears",
                ]
            )
        health_score = round(
            max(
                0.0,
                min(
                    1.0,
                    0.56
                    + min(0.22, float(learning_snapshot.get("known_contexts", 0)) * 0.035)
                    + min(0.15, max(0.0, average_reward) * 0.025)
                    + min(0.08, float(learning_snapshot.get("known_contexts", 0)) * 0.01)
                    - min(0.32, len(failures) * 0.06),
                ),
            ),
            3,
        )
        return {
            "repeated_failures": len(failures),
            "weakest_action": weakest_action,
            "average_reward": round(average_reward, 3),
            "health_score": health_score,
            "repair_loop": {
                "monitor": "track failures, reward drift, and context coverage",
                "analyze": "identify weakest repeated action and current reward trend",
                "plan": repair_plan,
                "execute": "apply behavior changes next cycle and keep only the first repair step active",
            },
            "recommendations": recommendations,
        }
