"""Lightweight internet connector for trusted public knowledge lookup."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote
from urllib.request import urlopen


@dataclass
class InternetConnector:
    """Fetches short web knowledge snippets with graceful fallback."""

    enabled: bool = True
    timeout_sec: float = 4.0
    last_fetch: dict[str, Any] = field(default_factory=dict)

    def search_summary(self, query: str) -> dict[str, Any]:
        cleaned = (query or "").strip()
        if not cleaned:
            return {"query": "", "status": "skipped", "summary": "No query provided."}
        if not self.enabled:
            return {
                "query": cleaned,
                "status": "disabled",
                "summary": "Internet access is disabled in settings.",
            }
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/{0}".format(quote(cleaned))
        try:
            with urlopen(url, timeout=self.timeout_sec) as response:  # noqa: S310
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            result = {
                "query": cleaned,
                "status": "error",
                "summary": "Unable to fetch internet summary.",
                "error": str(exc),
            }
            self.last_fetch = result
            return result

        summary = payload.get("extract") or "No summary found for this topic."
        result = {
            "query": cleaned,
            "status": "ok",
            "title": payload.get("title", cleaned),
            "summary": summary,
            "source": payload.get("content_urls", {}).get("desktop", {}).get("page", ""),
        }
        self.last_fetch = result
        return result
