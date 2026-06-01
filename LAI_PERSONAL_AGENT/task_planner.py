"""JSON task plan generation for the LAI personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from LAI_PERSONAL_AGENT.semantic_intelligence import SemanticIntentEngine


STEP_TEMPLATES: dict[str, dict[str, Any]] = {
    "search": {
        "description": "Research required information or libraries",
        "sub_steps": [
            "Normalize the request into search-ready terms",
            "Identify the strongest keywords and targets",
            "Prepare a research action plan",
        ],
        "expected_result": "Relevant research targets identified and ready for execution",
    },
    "project": {
        "description": "Prepare or scaffold the project workspace",
        "sub_steps": [
            "Resolve the target project type",
            "Identify required folders and starter files",
            "Prepare a scaffold-ready structure",
        ],
        "expected_result": "Project structure requirements are defined",
    },
    "browser": {
        "description": "Prepare browser automation flow",
        "sub_steps": [
            "Determine the target browser",
            "Map the destination page or query",
            "Define the browser interaction sequence",
        ],
        "expected_result": "Browser automation steps are ready for execution",
    },
    "script": {
        "description": "Generate executable scripts or modules",
        "sub_steps": [
            "Choose the script type and target file",
            "Define required imports and helper functions",
            "Prepare execution and validation notes",
        ],
        "expected_result": "Script generation requirements are captured",
    },
    "report": {
        "description": "Prepare logs, summaries, and completion reporting",
        "sub_steps": [
            "Define what should be logged",
            "List expected result artifacts",
            "Prepare summary structure",
        ],
        "expected_result": "Reporting requirements are captured",
    },
}


@dataclass(slots=True)
class JsonTaskPlanner:
    """Builds machine-readable task plans from high-level goals."""

    semantic_engine: SemanticIntentEngine = field(default_factory=SemanticIntentEngine)

    def build_plan(self, goal: str, phase: int, preferred_apps: list[str] | None = None) -> dict[str, Any]:
        """Generate a JSON task plan for a high-level goal."""
        preferred_apps = preferred_apps or []
        semantic_profile = self.semantic_engine.build_goal_profile(goal)
        categories = self._categories_for_goal(semantic_profile["keywords"])
        steps = []
        for index, category in enumerate(categories, start=1):
            template = STEP_TEMPLATES[category]
            steps.append(
                {
                    "step_number": index,
                    "category": category,
                    "description": template["description"],
                    "sub_steps": list(template["sub_steps"]),
                    "expected_result": template["expected_result"],
                }
            )
        return {
            "goal": goal,
            "phase": phase,
            "agent_name": "LAI",
            "semantic_profile": semantic_profile,
            "preferred_apps": list(preferred_apps),
            "steps": steps,
        }

    def _categories_for_goal(self, keywords: list[str]) -> list[str]:
        categories: list[str] = []
        keyword_set = set(keywords)
        if {"search", "browser", "internet", "chrome", "edge"} & keyword_set:
            categories.append("search")
            categories.append("browser")
        if {"project", "python", "code", "file", "module"} & keyword_set:
            categories.append("project")
            categories.append("script")
        if not categories:
            categories.extend(["project", "script"])
        if "report" not in categories:
            categories.append("report")

        ordered: list[str] = []
        for category in categories:
            if category not in ordered:
                ordered.append(category)
        return ordered
