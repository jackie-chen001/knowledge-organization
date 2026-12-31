"""Mock OpenAI-compatible upstream used by 小云平台 (pure standard library)."""

from __future__ import annotations

import json
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class MockHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _json(self, status: int, payload: dict[str, Any], headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._json(200, {"ok": True, "service": "mock-upstream"})
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        if self.path not in ("/v1/chat/completions", "/chat/completions"):
            self._json(404, {"error": {"message": "not found"}})
            return
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            req = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            self._json(400, {"error": {"message": "invalid json"}})
            return

        model = str(req.get("model", "mock-model"))
        messages = req.get("messages", [])
        stream = bool(req.get("stream", False))
        text = " ".join(
            str(m.get("content", "")) for m in messages
            if isinstance(m, dict) and m.get("content") is not None
        )
        prompt_tokens = estimate_tokens(text)

        if model == "mock-429":
            self._json(429, {"error": {"message": "rate limited", "type": "rate_limit_error"}},
                       {"Retry-After": "1"})
            return
        if model == "mock-401":
            self._json(401, {"error": {"message": "bad key", "type": "authentication_error"}})
            return
        if model == "mock-500":
            self._json(500, {"error": {"message": "upstream error", "type": "server_error"}})
            return

        if model == "mock-slow":
            time.sleep(2.0)
        elif getattr(self.server, "latency_ms", 0):
            time.sleep(self.server.latency_ms / 1000.0)

        reply = f"[mock:{model}] 收到 {len(messages)} 条消息，这是 小云平台 的演示回答。"
        completion_tokens = estimate_tokens(reply)
        usage = {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        }
        chat_id = "chatcmpl-" + uuid.uuid4().hex[:12]

        if not stream:
            self._json(200, {
                "id": chat_id,
                "object": "chat.completion",
                "created": int(time.time()),
                "model": model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": reply},
                             "finish_reason": "stop"}],
                "usage": usage,
            })
            return

        self.close_connection = True
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        self.end_headers()
        try:
            pieces = [reply[i:i + 6] for i in range(0, len(reply), 6)] or [""]
            for piece in pieces:
                chunk = {
                    "id": chat_id, "object": "chat.completion.chunk",
                    "created": int(time.time()), "model": model,
                    "choices": [{"index": 0, "delta": {"content": piece}, "finish_reason": None}],
                }
                self.wfile.write(f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode("utf-8"))
                self.wfile.flush()
                delay_ms = getattr(self.server, "chunk_delay_ms", 5)
                if delay_ms:
                    time.sleep(delay_ms / 1000.0)
            final = {
                "id": chat_id, "object": "chat.completion.chunk",
                "created": int(time.time()), "model": model,
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                "usage": usage,
            }
            self.wfile.write(f"data: {json.dumps(final, ensure_ascii=False)}\n\n".encode("utf-8"))
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass


def make_server(port: int = 9100, latency_ms: int = 0, chunk_delay_ms: int = 5,
                verbose: bool = False) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", port), MockHandler)
    server.allow_reuse_address = True
    server.latency_ms = latency_ms
    server.chunk_delay_ms = chunk_delay_ms
    server.verbose = verbose
    return server
