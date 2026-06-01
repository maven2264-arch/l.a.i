"""Emotion decay rules."""

from __future__ import annotations


class EmotionDecay:
    """Moves emotional values back toward neutral over time."""

    def __init__(self, neutral_value: float = 0.5, decay_rate: float = 0.05) -> None:
        self.neutral_value = neutral_value
        self.decay_rate = decay_rate

    def apply(self, value: float) -> float:
        if value > self.neutral_value:
            return max(self.neutral_value, value - self.decay_rate)
        if value < self.neutral_value:
            return min(self.neutral_value, value + self.decay_rate)
        return value
