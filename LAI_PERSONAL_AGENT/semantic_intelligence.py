"""Semantic intent helpers for robust personal-agent interpretation."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from difflib import get_close_matches
from typing import Any


TOKEN_PATTERN = re.compile(r"[a-z0-9_]+")


@dataclass(slots=True)
class SemanticIntentEngine:
    """Builds lightweight embeddings and fuzzy-normalized intent profiles."""

    shorthand_map: dict[str, str] = field(
        default_factory=lambda: {
            "pls": "please",
            "u": "you",
            "py": "python",
            "vscode": "vs code",
            "vs": "vs code",
            "proj": "project",
            "env": "environment",
            "cfg": "config",
            "mem": "memory",
            "auto": "automation",
            "img": "image",
            "scrn": "screen",
            "cmd": "command",
        }
    )
    domain_terms: tuple[str, ...] = (
        "chrome",
        "edge",
        "browser",
        "internet",
        "search",
        "task",
        "plan",
        "project",
        "python",
        "powershell",
        "memory",
        "report",
        "automation",
        "screen",
        "vision",
        "module",
        "script",
        "file",
        "code",
        "goal",
        "step",
        "vscode",
        "office",
        "word",
        "excel",
        "outlook",
        "teams",
    )

    def normalize_text(self, text: str) -> str:
        """Normalize shorthand and simple misspellings into a stable string."""
        raw_tokens = TOKEN_PATTERN.findall(text.lower())
        normalized_tokens: list[str] = []
        for token in raw_tokens:
            mapped = self.shorthand_map.get(token, token)
            for subtoken in mapped.split():
                close = get_close_matches(subtoken, self.domain_terms, n=1, cutoff=0.83)
                normalized_tokens.append(close[0] if close else subtoken)
        return " ".join(normalized_tokens)

    def tokenize(self, text: str) -> list[str]:
        """Normalize and tokenize a string."""
        normalized = self.normalize_text(text)
        return TOKEN_PATTERN.findall(normalized)

    def embed_text(self, text: str) -> dict[str, float]:
        """Create a simple normalized sparse embedding map."""
        tokens = self.tokenize(text)
        if not tokens:
            return {}
        counts: dict[str, float] = {}
        for token in tokens:
            counts[token] = counts.get(token, 0.0) + 1.0
        magnitude = math.sqrt(sum(value * value for value in counts.values()))
        if magnitude == 0.0:
            return counts
        return {token: round(value / magnitude, 6) for token, value in counts.items()}

    def similarity(self, left: str, right: str) -> float:
        """Return cosine similarity between two text embeddings."""
        left_embedding = self.embed_text(left)
        right_embedding = self.embed_text(right)
        if not left_embedding or not right_embedding:
            return 0.0
        overlap = set(left_embedding) & set(right_embedding)
        score = sum(left_embedding[token] * right_embedding[token] for token in overlap)
        return round(max(0.0, min(1.0, score)), 6)

    def build_goal_profile(self, goal: str, steps: list[str] | None = None) -> dict[str, Any]:
        """Create a semantic profile for a goal and optional step list."""
        steps = steps or []
        normalized_goal = self.normalize_text(goal)
        normalized_steps = [self.normalize_text(step) for step in steps]
        combined = " ".join([normalized_goal] + normalized_steps)
        return {
            "goal": goal,
            "normalized_goal": normalized_goal,
            "normalized_steps": normalized_steps,
            "embedding": self.embed_text(combined),
            "keywords": self.tokenize(combined),
            "robustness_score": self._robustness_score(normalized_goal, normalized_steps),
        }

    def match_best(self, query: str, candidates: list[str]) -> dict[str, Any]:
        """Rank candidate strings against the query."""
        normalized_query = self.normalize_text(query)
        ranked = []
        for candidate in candidates:
            ranked.append(
                {
                    "candidate": candidate,
                    "normalized_candidate": self.normalize_text(candidate),
                    "score": self.similarity(normalized_query, candidate),
                }
            )
        ranked.sort(key=lambda item: item["score"], reverse=True)
        return {
            "query": query,
            "normalized_query": normalized_query,
            "best_match": ranked[0] if ranked else None,
            "candidates": ranked,
        }

    def _robustness_score(self, goal: str, steps: list[str]) -> float:
        """Estimate whether a goal profile is specific enough for automation."""
        token_count = len(self.tokenize(goal))
        step_bonus = min(0.3, len(steps) * 0.06)
        domain_bonus = min(0.3, sum(1 for token in self.tokenize(goal) if token in self.domain_terms) * 0.05)
        return round(min(1.0, 0.25 + min(0.25, token_count * 0.04) + step_bonus + domain_bonus), 3)
