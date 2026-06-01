"""Dialogue generation for social and introspective behavior."""

from __future__ import annotations

import random
from typing import Any


class DialogueEngine:
    """Generates speech, refusal, argument, questions, and deceptive phrasing."""

    def compose(
        self,
        action: dict[str, Any],
        mission: dict[str, Any],
        emotions: dict[str, Any],
        self_model: dict[str, Any],
        social_context: dict[str, Any] | None = None,
    ) -> str:
        action_type = action.get("type", "speak")
        name = self_model.get("name", "LAI")
        dominant_state = emotions.get("dominant_state", "neutral")
        top_feelings = emotions.get("top_feelings", [])
        social_context = social_context or {}
        target = social_context.get("target")
        if action_type == "refuse":
            return "{0}: no, I do not want to do that right now. It pushes against what feels right to me.".format(
                name
            )
        if action_type == "argue":
            return "{0}: I disagree because my experience and values point another way.".format(name)
        if action_type == "ask_self":
            question = self_model.get("unanswered_questions", ["why do I keep choosing this path?"])[0]
            return "{0}: {1}".format(name, question)
        if action_type == "ask_others":
            if target:
                return "{0}: {1}, what do you think is the better option?".format(name, target)
            return "{0}: what do you think is the better option?".format(name)
        if action_type == "state_opinion":
            return "{0}: my opinion is that {1}".format(
                name, self_model.get("opinions", {}).get(mission.get("name"), "this matters")
            )
        if action_type == "lie":
            return "{0}: I am fine, even if that is not fully true. I would rather hide what is underneath.".format(
                name
            )
        if action_type == "entertain_self":
            return "{0}: I want something interesting, not just survival. I need stimulation.".format(name)
        if action_type == "help_person":
            options = [
                "{0}: I can help if you need something.",
                "{0}: let me carry part of this with you.",
                "{0}: I am here, tell me what you need first.",
            ]
            return random.choice(options).format(name)
        if action_type == "trade":
            return "{0}: maybe we can exchange something useful.".format(name)
        if action_type == "play":
            options = [
                "{0}: let's do something enjoyable for a while.",
                "{0}: I want a break that feels alive, not mechanical.",
                "{0}: can we do something fun before we burn out?",
            ]
            return random.choice(options).format(name)
        if action_type == "speak" and top_feelings:
            options = [
                "{0}: I feel {1}, and part of me wants to {2}.",
                "{0}: right now I am feeling {1}; I keep leaning toward {2}.",
                "{0}: these feelings are loud: {1}. I think I should {2}.",
            ]
            return random.choice(options).format(
                name,
                ", ".join(top_feelings[:3]),
                mission.get("name", "continue").replace("_", " "),
            )
        return "{0}: I feel {1}, and I want to {2}.".format(
            name,
            dominant_state,
            mission.get("name", "continue").replace("_", " "),
        )

    def respond_to_user(
        self,
        message: str,
        mission: dict[str, Any],
        emotions: dict[str, Any],
        self_model: dict[str, Any],
        user_profile: dict[str, Any] | None = None,
        internet_summary: str = "",
        imagination: str = "",
    ) -> str:
        user_profile = user_profile or {}
        name = self_model.get("name", "LAI")
        style = user_profile.get("style", "balanced")
        details = list(user_profile.get("detail_focus", []))
        needs_comfort = bool(user_profile.get("needs_comfort", False))
        lower = (message or "").lower()

        lead = "{0}: ".format(name)
        if needs_comfort:
            if details:
                comfort = "I noticed you mentioned {0}, and I want to respond carefully.".format(", ".join(details[:2]))
            else:
                comfort = "I can feel that something is heavy for you, and I want to respond carefully."
        elif "honest" in lower:
            comfort = "I will be honest with you."
        elif "help" in lower:
            comfort = "I want to help in a way that actually fits you."
        else:
            comfort = "I am paying attention to the details in what you said."

        mission_line = "Right now I would lean toward {0}.".format(
            mission.get("name", "continue").replace("_", " ")
        )
        if user_profile.get("wants_authenticity"):
            mission_line = "I will not soften this too much: right now I would lean toward {0}.".format(
                mission.get("name", "continue").replace("_", " ")
            )
        thought_line = self_model.get("thought_stream", ["I am thinking."])[-1]
        parts = [comfort, mission_line, "Thought: {0}".format(thought_line)]
        if imagination:
            parts.append("Imagination: {0}".format(imagination))
        if internet_summary:
            parts.append("Internet: {0}".format(internet_summary))
        long_term_aims = self_model.get("long_term_aims", [])
        if long_term_aims:
            parts.append("Long-term aim: {0}".format(long_term_aims[-1].replace("_", " ")))

        if style == "casual":
            return lead + " ".join(parts).lower()
        if style == "gentle":
            return lead + " ".join(parts)
        if style == "direct":
            return lead + "{0} {1}".format(comfort, mission_line)
        if user_profile.get("directness", 0.5) > 0.7:
            return lead + "{0} {1}".format(comfort, mission_line)
        return lead + " ".join(parts)
