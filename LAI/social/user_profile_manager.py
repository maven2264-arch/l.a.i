"""User profile tracking and relationship continuity for chat."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


@dataclass
class UserProfile:
    """Tracks a user's interaction patterns and relationship evolution."""

    user_id: str
    first_seen: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    last_seen: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    conversation_count: int = 0
    total_messages: int = 0
    interaction_history: list[dict[str, Any]] = field(default_factory=list)
    detected_interests: list[str] = field(default_factory=list)
    communication_style: dict[str, float] = field(default_factory=lambda: {
        "formality": 0.5,
        "curiosity": 0.5,
        "humor": 0.5,
        "depth": 0.5,
    })
    relationship_score: float = 0.5
    topics_discussed: dict[str, int] = field(default_factory=dict)
    memorable_moments: list[str] = field(default_factory=list)


class UserProfileManager:
    """Manages long-term user profiles and relationship continuity."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self.data_dir = Path(data_dir or Path.cwd() / "user_profiles")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.profiles: dict[str, UserProfile] = {}
        self._load_all_profiles()

    def get_or_create_profile(self, user_id: str) -> UserProfile:
        """Get existing profile or create new one."""
        if user_id in self.profiles:
            return self.profiles[user_id]
        
        profile = UserProfile(user_id=user_id)
        self.profiles[user_id] = profile
        return profile

    def record_interaction(self, user_id: str, message: str, response: str, metadata: dict[str, Any] | None = None) -> None:
        """Record a user interaction."""
        profile = self.get_or_create_profile(user_id)
        profile.last_seen = datetime.now(UTC).isoformat()
        profile.total_messages += 1
        
        interaction = {
            "timestamp": datetime.now(UTC).isoformat(),
            "message": message,
            "response": response[:200],
            "metadata": metadata or {},
        }
        profile.interaction_history.append(interaction)
        profile.interaction_history = profile.interaction_history[-100:]
        
        self._update_communication_style(profile, message)
        self._save_profile(profile)

    def _update_communication_style(self, profile: UserProfile, message: str) -> None:
        """Update detected communication style from message."""
        lower = message.lower()
        
        if "?" in message:
            profile.communication_style["curiosity"] = min(1.0, profile.communication_style["curiosity"] + 0.05)
        
        if any(word in lower for word in ("lol", "haha", "😂", ":)")):
            profile.communication_style["humor"] = min(1.0, profile.communication_style["humor"] + 0.05)
        
        word_count = len(message.split())
        if word_count > 20:
            profile.communication_style["depth"] = min(1.0, profile.communication_style["depth"] + 0.03)

    def add_memorable_moment(self, user_id: str, moment: str) -> None:
        """Record a significant moment in the relationship."""
        profile = self.get_or_create_profile(user_id)
        profile.memorable_moments.append(moment)
        profile.memorable_moments = profile.memorable_moments[-20:]
        profile.relationship_score = min(1.0, profile.relationship_score + 0.1)
        self._save_profile(profile)

    def update_interests(self, user_id: str, interests: list[str]) -> None:
        """Update detected user interests."""
        profile = self.get_or_create_profile(user_id)
        for interest in interests:
            if interest not in profile.detected_interests:
                profile.detected_interests.append(interest)
            profile.topics_discussed[interest] = profile.topics_discussed.get(interest, 0) + 1
        profile.detected_interests = profile.detected_interests[:15]
        self._save_profile(profile)

    def get_context_for_response(self, user_id: str) -> dict[str, Any]:
        """Get context for personalizing response to user."""
        profile = self.get_or_create_profile(user_id)
        recent = profile.interaction_history[-5:] if profile.interaction_history else []
        return {
            "known_user": profile.total_messages > 0,
            "relationship_score": profile.relationship_score,
            "interests": profile.detected_interests[:5],
            "communication_style": profile.communication_style,
            "recent_topics": sorted(
                profile.topics_discussed.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5],
            "recent_interactions": recent,
            "memorable_moments": profile.memorable_moments[-3:] if profile.memorable_moments else [],
        }

    def _save_profile(self, profile: UserProfile) -> None:
        """Save profile to disk."""
        filepath = self.data_dir / f"{profile.user_id}.json"
        data = {
            "user_id": profile.user_id,
            "first_seen": profile.first_seen,
            "last_seen": profile.last_seen,
            "conversation_count": profile.conversation_count,
            "total_messages": profile.total_messages,
            "interaction_history": profile.interaction_history[-50:],
            "detected_interests": profile.detected_interests,
            "communication_style": profile.communication_style,
            "relationship_score": profile.relationship_score,
            "topics_discussed": profile.topics_discussed,
            "memorable_moments": profile.memorable_moments,
        }
        filepath.write_text(json.dumps(data, indent=2))

    def _load_all_profiles(self) -> None:
        """Load all saved profiles from disk."""
        for filepath in self.data_dir.glob("*.json"):
            try:
                data = json.loads(filepath.read_text())
                profile = UserProfile(
                    user_id=data.get("user_id", filepath.stem),
                    first_seen=data.get("first_seen", datetime.now(UTC).isoformat()),
                    last_seen=data.get("last_seen", datetime.now(UTC).isoformat()),
                    conversation_count=data.get("conversation_count", 0),
                    total_messages=data.get("total_messages", 0),
                    interaction_history=data.get("interaction_history", []),
                    detected_interests=data.get("detected_interests", []),
                    communication_style=data.get("communication_style", {}),
                    relationship_score=data.get("relationship_score", 0.5),
                    topics_discussed=data.get("topics_discussed", {}),
                    memorable_moments=data.get("memorable_moments", []),
                )
                self.profiles[profile.user_id] = profile
            except (json.JSONDecodeError, IOError):
                pass

    def get_all_stats(self) -> dict[str, Any]:
        """Get statistics about all tracked users."""
        return {
            "total_users": len(self.profiles),
            "total_interactions": sum(p.total_messages for p in self.profiles.values()),
            "avg_relationship_score": sum(p.relationship_score for p in self.profiles.values()) / max(1, len(self.profiles)),
            "profiles": [
                {
                    "user_id": p.user_id,
                    "messages": p.total_messages,
                    "relationship": round(p.relationship_score, 2),
                    "interests": p.detected_interests[:3],
                }
                for p in sorted(self.profiles.values(), key=lambda x: x.total_messages, reverse=True)[:10]
            ],
        }
