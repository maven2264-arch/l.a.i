"""Minimal local monitoring server for LAI state."""

from __future__ import annotations

import json
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Callable
from urllib.parse import parse_qs, urlparse

from LAI.config.settings import Settings


@dataclass
class LiveMonitorServer:
    """Hosts a local HTTP endpoint that reports current LAI state."""

    settings: Settings
    snapshot_provider: Callable[[], dict[str, object]]
    chat_provider: Callable[[str, bool], dict[str, object]] | None = None
    internet_provider: Callable[[str], dict[str, object]] | None = None

    def start(self) -> None:
        handler = self._build_handler(
            self.snapshot_provider,
            self.chat_provider,
            self.internet_provider,
        )
        self.server = ThreadingHTTPServer((self.settings.host, self.settings.monitor_port), handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @staticmethod
    def _build_handler(
        snapshot_provider: Callable[[], dict[str, object]],
        chat_provider: Callable[[str, bool], dict[str, object]] | None,
        internet_provider: Callable[[str], dict[str, object]] | None,
    ):
        class Handler(BaseHTTPRequestHandler):
            def _send_common_headers(self, content_type: str, content_length: int) -> None:
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(content_length))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")

            def do_GET(self) -> None:  # noqa: N802
                parsed = urlparse(self.path)
                requested_profile = parse_qs(parsed.query).get("profile", [""])[0].strip().lower()
                snapshot = LiveMonitorServer._resolve_snapshot(snapshot_provider, requested_profile)
                if parsed.path in {"/", "/dashboard"}:
                    payload = LiveMonitorServer._render_dashboard(snapshot).encode("utf-8")
                    content_type = "text/html; charset=utf-8"
                elif parsed.path == "/state":
                    payload = json.dumps(snapshot).encode("utf-8")
                    content_type = "application/json"
                elif parsed.path == "/internet":
                    query = parse_qs(parsed.query).get("q", [""])[0].strip()
                    if internet_provider:
                        payload = json.dumps(internet_provider(query)).encode("utf-8")
                    else:
                        payload = json.dumps(
                            {"status": "disabled", "summary": "Internet provider unavailable."}
                        ).encode("utf-8")
                    content_type = "application/json"
                else:
                    payload = json.dumps(snapshot).encode("utf-8")
                    content_type = "application/json"
                self.send_response(200)
                self._send_common_headers(content_type, len(payload))
                self.end_headers()
                self.wfile.write(payload)

            def do_POST(self) -> None:  # noqa: N802
                if self.path != "/chat":
                    self.send_response(404)
                    self.end_headers()
                    return
                length = int(self.headers.get("Content-Length", "0"))
                body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
                try:
                    payload = json.loads(body)
                except json.JSONDecodeError:
                    payload = {}
                message = str(payload.get("message", "")).strip()
                use_internet = bool(payload.get("internet", True))
                if chat_provider:
                    response = chat_provider(message, use_internet)
                else:
                    response = {"message": "Chat provider unavailable.", "used_internet": False}
                encoded = json.dumps(response).encode("utf-8")
                self.send_response(200)
                self._send_common_headers("application/json", len(encoded))
                self.end_headers()
                self.wfile.write(encoded)

            def do_OPTIONS(self) -> None:  # noqa: N802
                self.send_response(204)
                self._send_common_headers("application/json", 0)
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                del format, args

        return Handler

    @staticmethod
    def _resolve_snapshot(
        snapshot_provider: Callable[[], dict[str, object]],
        requested_profile: str,
    ) -> dict[str, object]:
        current = snapshot_provider()
        active_profile = str(current.get("agent_profile", "lai")).lower()
        if not requested_profile or requested_profile == active_profile:
            return current
        loaded = LiveMonitorServer._load_snapshot_from_disk(current, requested_profile)
        return loaded or current

    @staticmethod
    def _load_snapshot_from_disk(current_snapshot: dict[str, object], profile: str) -> dict[str, object]:
        memory_counts = current_snapshot.get("memory_counts", {})
        short_count = memory_counts.get("short_term", 0) if isinstance(memory_counts, dict) else 0
        current_file = "snapshot.json"
        if profile == "bai":
            current_file = "snapshot_bai.json"
        try:
            # best effort: derive project data path from current process CWD shape
            import os

            base = os.path.join(os.getcwd(), "LAI", "data")
            path = os.path.join(base, current_file)
            if not os.path.exists(path):
                return {}
            with open(path, "r", encoding="utf-8") as handle:
                loaded = json.load(handle)
            if "agent_profile" not in loaded:
                loaded["agent_profile"] = profile
            if "memory_counts" not in loaded:
                loaded["memory_counts"] = {"short_term": short_count, "long_term": 0}
            return loaded
        except Exception:  # noqa: BLE001
            return {}

    @staticmethod
    def _render_dashboard(snapshot: dict[str, object]) -> str:
        emotions = snapshot.get("emotions", {})
        learning = snapshot.get("learning", {})
        mission = snapshot.get("mission", {})
        self_improvement = snapshot.get("self_improvement", {})
        cognition = snapshot.get("cognition_profile", {})
        internet = snapshot.get("internet", {})
        memory_recognition = snapshot.get("memory_recognition", {})
        perceived_environment = snapshot.get("perceived_environment", {})
        live_feed = snapshot.get("live_feed", [])
        last_result = snapshot.get("last_result", {})
        agent_name = snapshot.get("agent_name", "LAI")
        agent_profile = snapshot.get("agent_profile", "lai")
        return """
<html>
<head><title>LAI Dashboard</title></head>
<body>
<h1>{agent_name} Live Dashboard</h1>
<h2>Identity</h2>
<pre>{identity}</pre>
<h2>Mission</h2>
<pre>{mission}</pre>
<h2>Emotions</h2>
<pre>{emotions}</pre>
<h2>Memory Recognition</h2>
<pre>{memory_recognition}</pre>
<h2>Learning</h2>
<pre>{learning}</pre>
<h2>Self Improvement</h2>
<pre>{self_improvement}</pre>
<h2>Cognition Profile</h2>
<pre>{cognition}</pre>
<h2>Internet</h2>
<pre>{internet}</pre>
<h2>Perceived Environment</h2>
<pre>{perceived_environment}</pre>
<h2>Live Feed</h2>
<pre>{live_feed}</pre>
<h2>Last Result</h2>
<pre>{last_result}</pre>
</body>
</html>
""".format(
            agent_name=agent_name,
            identity=json.dumps({"agent_name": agent_name, "agent_profile": agent_profile}, indent=2),
            mission=json.dumps(mission, indent=2),
            emotions=json.dumps(emotions, indent=2),
            memory_recognition=json.dumps(memory_recognition, indent=2),
            learning=json.dumps(learning, indent=2),
            self_improvement=json.dumps(self_improvement, indent=2),
            cognition=json.dumps(cognition, indent=2),
            internet=json.dumps(internet, indent=2),
            perceived_environment=json.dumps(perceived_environment, indent=2),
            live_feed=json.dumps(live_feed[-20:], indent=2),
            last_result=json.dumps(last_result, indent=2),
        )
