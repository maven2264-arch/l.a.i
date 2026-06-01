"""Structured browser workflow planning for the LAI personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import quote
from typing import Any

from LAI_PERSONAL_AGENT.app_registry import AppAvailabilityRegistry
from LAI_PERSONAL_AGENT.semantic_intelligence import SemanticIntentEngine


@dataclass(slots=True)
class BrowserWorkflowPlanner:
    """Builds browser launch and navigation plans for Chrome and Edge."""

    registry: AppAvailabilityRegistry = field(default_factory=AppAvailabilityRegistry)
    semantic_engine: SemanticIntentEngine = field(default_factory=SemanticIntentEngine)

    def build_search_flow(
        self,
        query: str,
        preferred_browser: str = "chrome",
    ) -> dict[str, Any]:
        """Create a browser search workflow with availability metadata."""
        normalized_query = self.semantic_engine.normalize_text(query)
        browser_choice = self._choose_browser(preferred_browser)
        target_url = "https://www.google.com/search?q={0}".format(quote(normalized_query))
        return {
            "flow_type": "search",
            "browser": browser_choice["app_name"],
            "browser_available": browser_choice["available"],
            "browser_path": browser_choice["detected_path"],
            "normalized_query": normalized_query,
            "target_url": target_url,
            "launch_args": [target_url],
            "steps": [
                "confirm browser availability",
                "launch browser with target URL",
                "wait for the page to load",
                "verify the page target matches the query",
            ],
        }

    def build_navigation_flow(
        self,
        url: str,
        preferred_browser: str = "chrome",
    ) -> dict[str, Any]:
        """Create a direct navigation workflow for a safe URL."""
        safe_url = self._normalize_url(url)
        browser_choice = self._choose_browser(preferred_browser)
        return {
            "flow_type": "navigate",
            "browser": browser_choice["app_name"],
            "browser_available": browser_choice["available"],
            "browser_path": browser_choice["detected_path"],
            "target_url": safe_url,
            "launch_args": [safe_url],
            "steps": [
                "confirm browser availability",
                "launch browser with direct URL",
                "wait for the page to load",
                "verify the loaded URL",
            ],
        }

    def _choose_browser(self, preferred_browser: str) -> dict[str, Any]:
        preferred = self.registry.check_app(preferred_browser)
        if preferred["available"]:
            return preferred
        edge = self.registry.check_app("edge")
        if edge["available"]:
            return edge
        return preferred

    @staticmethod
    def _normalize_url(url: str) -> str:
        if url.startswith("http://") or url.startswith("https://"):
            return url
        return "https://{0}".format(url.lstrip("/"))
