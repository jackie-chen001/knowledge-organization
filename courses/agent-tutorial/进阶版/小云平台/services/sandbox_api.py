"""HTTP API for the V4 sandbox slice (default dry-run)."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from lib.sandbox import SandboxService


class SandboxHandler(BaseHTTPRequestHandler):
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

    def _tenant(self) -> str:
        return self.headers.get("X-Tenant") or "demo"

    def _read_json(self) -> dict[str, Any] | None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            obj = json.loads(raw or b"{}")
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            return None

    def do_GET(self) -> None:  # noqa: N802
        path = urlsplit(self.path).path
        if path == "/health":
            self._json(200, {"ok": True, "service": "sandbox", "allow_docker": self.server.allow_docker})
            return
        if path == "/api/sandbox/runs":
            self._json(200, {"runs": self.server.sandbox.list_runs(self._tenant())})
            return
        if path.startswith("/api/sandbox/runs/"):
            run_id = path.split("/")[4]
            run = self.server.sandbox.get_run(run_id)
            if run is None or run["tenant_id"] != self._tenant():
                self._json(404, {"error": {"message": "sandbox run not found"}})
                return
            run = dict(run)
            run["command"] = run["output"] if run["status"] == "dry_run" else None
            self._json(200, {"run": run})
            return
        self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        path = urlsplit(self.path).path
        if path != "/api/sandbox/runs":
            self._json(404, {"error": {"message": "not found"}})
            return
        body = self._read_json()
        if body is None or "cmd" not in body:
            self._json(400, {"error": {"message": "cmd is required"}})
            return
        dry_run = bool(body.get("dry_run", True))
        if not dry_run and not self.server.allow_docker:
            self._json(403, {"error": {"message": "docker execution disabled; start with --allow-docker",
                                       "type": "docker_disabled"}})
            return
        run = self.server.sandbox.create_run(
            tenant_id=self._tenant(),
            cmd=str(body["cmd"]),
            image=str(body.get("image", "python:3.12-slim")),
            timeout=float(body.get("timeout", 5.0)),
            dry_run=dry_run,
        )
        self._json(201, {"run": run})


def make_server(port: int = 9400, db_path: str = "xiaoyun.db",
                allow_docker: bool = False, sandbox: SandboxService | None = None,
                verbose: bool = False) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", port), SandboxHandler)
    server.allow_reuse_address = True
    server.sandbox = sandbox or SandboxService(db_path, allow_docker=allow_docker)
    server.allow_docker = allow_docker
    server.verbose = verbose
    return server
