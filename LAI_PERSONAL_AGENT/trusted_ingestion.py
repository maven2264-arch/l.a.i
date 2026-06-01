"""Controlled internet ingestion for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import urlopen


def _timestamp() -> str:
    return datetime.now(UTC).isoformat()


@dataclass(slots=True)
class TrustedIngestionManager:
    """Fetches and caches content only from trusted source domains."""

    workspace_root: Path
    trusted_domains: tuple[str, ...] = (
        "openai.com",
        "platform.openai.com",
        "docs.python.org",
        "pypi.org",
        "learn.microsoft.com",
        "github.com",
    )
    cache_dir: Path = field(init=False)
    index_file: Path = field(init=False)

    def __post_init__(self) -> None:
        self.cache_dir = self.workspace_root / "tasks" / "ingestion_cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.cache_dir / "cache_index.json"
        if not self.index_file.exists():
            self.index_file.write_text(json.dumps({"entries": []}, indent=2), encoding="utf-8")

    def is_trusted_url(self, url: str) -> bool:
        """Return True when URL host is in the trusted domain allowlist."""
        host = (urlparse(url).hostname or "").lower()
        for domain in self.trusted_domains:
            if host == domain or host.endswith("." + domain):
                return True
        return False

    def fetch_text(self, url: str, timeout_seconds: int = 10) -> dict[str, Any]:
        """Fetch text content from a trusted URL and cache a preview."""
        if not self.is_trusted_url(url):
            raise ValueError("URL not in trusted domain allowlist")
        with urlopen(url, timeout=timeout_seconds) as response:  # nosec B310
            raw = response.read()
            text = raw.decode("utf-8", errors="replace")
        return self.cache_content(url=url, content=text)

    def cache_content(self, url: str, content: str) -> dict[str, Any]:
        """Cache ingested content and update the cache index."""
        parsed = urlparse(url)
        host = (parsed.hostname or "unknown").replace(".", "_")
        stem = parsed.path.strip("/").replace("/", "_") or "root"
        file_name = "{0}_{1}.txt".format(host, stem)
        target = self.cache_dir / file_name
        target.write_text(content, encoding="utf-8")

        entry = {
            "url": url,
            "cached_path": str(target),
            "cached_at": _timestamp(),
            "content_length": len(content),
            "preview": content[:240],
        }
        index = json.loads(self.index_file.read_text(encoding="utf-8"))
        index.setdefault("entries", []).append(entry)
        index["entries"] = index["entries"][-200:]
        self.index_file.write_text(json.dumps(index, indent=2), encoding="utf-8")
        return entry

    def cache_snapshot(self) -> dict[str, Any]:
        """Return the current cache index contents."""
        return json.loads(self.index_file.read_text(encoding="utf-8"))
