"""小云平台 V2/V3 orchestrator demo: sessions + leases/fencing + resumable streams."""

from __future__ import annotations

import json
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlsplit

from lib.engine import RunEngine
from lib.store import SessionStore
from lib.streams import EventStore


class OrchestratorHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any] | None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            obj = json.loads(raw or b"{}")
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            return None

    def _tenant(self) -> str:
        return self.headers.get("X-Tenant") or "demo"

    def _get_session_checked(self, session_id: str) -> dict[str, Any] | None:
        session = self.server.sessions.get_session(session_id)
        if session is None or session["tenant_id"] != self._tenant():
            return None
        return session

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlsplit(self.path)
        path = parsed.path

        if path == "/health":
            self._json(200, {"ok": True, "service": "orchestrator"})
            return

        if path.startswith("/api/sessions/") and path.endswith("/messages"):
            session_id = path.split("/")[3]
            if self._get_session_checked(session_id) is None:
                self._json(404, {"error": {"message": "session not found"}})
                return
            self._json(200, {"messages": self.server.sessions.list_messages(session_id, self._tenant())})
            return

        if path.startswith("/api/sessions/"):
            session_id = path.split("/")[3]
            session = self._get_session_checked(session_id)
            if session is None:
                self._json(404, {"error": {"message": "session not found"}})
                return
            self._json(200, {"session": session})
            return

        if path.startswith("/api/agent-runs/"):
            run_id = path.split("/")[3]
            run = self.server.engine.get_run(run_id)
            if run is None or run["tenant_id"] != self._tenant():
                self._json(404, {"error": {"message": "run not found"}})
                return
            self._json(200, {"run": run})
            return

        if path.startswith("/api/runs/") and path.endswith("/stream"):
            run_id = path.split("/")[3]
            query = parse_qs(parsed.query)
            after = 0
            if self.headers.get("Last-Event-ID"):
                try:
                    after = int(self.headers["Last-Event-ID"])
                except ValueError:
                    after = 0
            if "after" in query:
                try:
                    after = int(query["after"][0])
                except ValueError:
                    pass
            limit: int | None = None
            if "limit" in query:
                try:
                    limit = int(query["limit"][0])
                except ValueError:
                    limit = None

            events = self.server.events.replay(run_id, after)
            if limit is not None:
                events = events[:limit]
            self.close_connection = True
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            for event in events:
                try:
                    self.wfile.write(EventStore.format_sse(event))
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    break
            return

        self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlsplit(self.path)
        path = parsed.path

        if path == "/api/sessions":
            body = self._read_json()
            if body is None:
                self._json(400, {"error": {"message": "invalid json"}})
                return
            session_id = self.server.sessions.create_session(
                self._tenant(), str(body.get("title", "新会话"))
            )
            self._json(201, {"session_id": session_id})
            return

        if path.startswith("/api/sessions/") and path.endswith("/messages"):
            session_id = path.split("/")[3]
            if self._get_session_checked(session_id) is None:
                self._json(404, {"error": {"message": "session not found"}})
                return
            body = self._read_json()
            if body is None or "content" not in body:
                self._json(400, {"error": {"message": "content is required"}})
                return
            owner = self.headers.get("X-Owner") or "orchestrator"
            lease = self.server.sessions.acquire_lease(session_id, owner, ttl=5.0)
            if lease is None:
                self._json(409, {"error": {"message": "session is locked by another worker",
                                           "type": "session_locked"}})
                return
            try:
                result = self.server.sessions.append_message(
                    session_id, self._tenant(), str(body.get("role", "user")),
                    str(body["content"]), lease["fence_version"],
                )
            finally:
                self.server.sessions.release_lease(session_id, owner, lease["fence_version"])
            if not result.get("ok"):
                self._json(409, {"error": result})
                return
            self._json(201, {"message_id": result["message_id"],
                             "fence_version": result["fence_version"]})
            return

        if path.startswith("/api/sessions/") and path.endswith("/agent-runs"):
            session_id = path.split("/")[3]
            if self._get_session_checked(session_id) is None:
                self._json(404, {"error": {"message": "session not found"}})
                return
            body = self._read_json() or {}
            goal = str(body.get("goal", "演示任务"))
            budget = int(body.get("budget_tokens", 500))
            run = self.server.engine.create_run(self._tenant(), session_id, goal, budget)
            self._json(201, {"run": run})
            return

        if path.startswith("/api/agent-runs/") and path.endswith("/approve"):
            run_id = path.split("/")[3]
            run = self.server.engine.get_run(run_id)
            if run is None or run["tenant_id"] != self._tenant():
                self._json(404, {"error": {"message": "run not found"}})
                return
            body = self._read_json() or {}
            approved = bool(body.get("approved", True))
            result = self.server.engine.approve(run_id, approved)
            self._json(200, {"run": result})
            return

        if path.startswith("/api/agent-runs/") and path.endswith("/cancel"):
            run_id = path.split("/")[3]
            run = self.server.engine.get_run(run_id)
            if run is None or run["tenant_id"] != self._tenant():
                self._json(404, {"error": {"message": "run not found"}})
                return
            result = self.server.engine.cancel(run_id)
            self._json(200, {"run": result})
            return

        if path.startswith("/api/sessions/") and path.endswith("/runs"):
            session_id = path.split("/")[3]
            if self._get_session_checked(session_id) is None:
                self._json(404, {"error": {"message": "session not found"}})
                return
            body = self._read_json() or {}
            goal = str(body.get("goal", "演示任务"))
            run_id = "run-" + uuid.uuid4().hex[:12]
            self.server.events.append(run_id, "run.started", {"goal": goal})
            text = f"开始处理：{goal}。这是 小云平台 的可恢复流演示。"
            for i in range(0, len(text), 6):
                self.server.events.append(run_id, "token", {"text": text[i:i + 6]})
            self.server.events.append(run_id, "run.completed", {"text": text})
            self._json(202, {"run_id": run_id, "stream_url": f"/api/runs/{run_id}/stream"})
            return

        self._json(404, {"error": {"message": "not found"}})


def make_server(
    port: int = 9300,
    db_path: str = "xiaoyun.db",
    sessions: SessionStore | None = None,
    events: EventStore | None = None,
    engine: RunEngine | None = None,
    verbose: bool = False,
) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", port), OrchestratorHandler)
    server.allow_reuse_address = True
    server.sessions = sessions or SessionStore(db_path)
    server.events = events or EventStore(db_path)
    server.engine = engine or RunEngine(db_path, events=server.events)
    server.verbose = verbose
    return server
