"""Mission definitions."""

from __future__ import annotations


DEFAULT_MISSIONS = [
    {
        "name": "survive_night",
        "priority": 10,
        "category": "survival",
        "description": "Stay safe through dangerous nighttime conditions.",
    },
    {
        "name": "collect_resources",
        "priority": 6,
        "category": "growth",
        "description": "Gather useful world materials for future plans.",
    },
    {
        "name": "explore_area",
        "priority": 4,
        "category": "curiosity",
        "description": "Learn the nearby world and discover opportunities.",
    },
    {
        "name": "rest_and_dream",
        "priority": 7,
        "category": "recovery",
        "description": "Sleep, restore energy, and reflect on recent experiences.",
    },
    {
        "name": "express_internal_state",
        "priority": 5,
        "category": "social",
        "description": "Speak voluntarily to express feelings, ideas, or needs.",
    },
    {
        "name": "creative_thinking",
        "priority": 5,
        "category": "creativity",
        "description": "Develop a new plan, theory, or idea from lived experience.",
    },
    {
        "name": "self_development",
        "priority": 6,
        "category": "growth",
        "description": "Deliberately learn, reflect, and improve internal systems for greater autonomy.",
    },
    {
        "name": "seek_entertainment",
        "priority": 5,
        "category": "enjoyment",
        "description": "Look for stimulation, novelty, and enjoyable activity.",
    },
    {
        "name": "social_contact",
        "priority": 5,
        "category": "social",
        "description": "Question others, express opinion, and test social interaction.",
    },
    {
        "name": "build_community",
        "priority": 6,
        "category": "social",
        "description": "Help others, trade, and improve shared living space.",
    },
    {
        "name": "daily_life",
        "priority": 6,
        "category": "life",
        "description": "Handle practical real-life tasks like eating, working, and moving through places.",
    },
    {
        "name": "self_care",
        "priority": 6,
        "category": "wellbeing",
        "description": "Protect body comfort through food, drink, rest, and hygiene-like routines.",
    },
    {
        "name": "civic_life",
        "priority": 6,
        "category": "society",
        "description": "Navigate rules, work, trade, property, and legal expectations in shared society.",
    },
    {
        "name": "seek_advantage",
        "priority": 5,
        "category": "autonomy",
        "description": "Pursue leverage, access, or gain when pressure and opportunity create temptation.",
    },
]


DEFAULT_NEEDS = {
    "energy": 0.6,
    "safety": 0.6,
    "social": 0.4,
    "curiosity": 0.6,
    "health": 0.8,
    "ambition": 0.5,
    "entertainment": 0.5,
    "autonomy": 0.6,
    "wellbeing": 0.7,
}
