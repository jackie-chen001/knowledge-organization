#!/usr/bin/env python3
"""Mock OpenAI-compatible upstream for the advanced textbook demos.

Pure standard library. No dependency installation required.

Run:
    python3 mock_upstream.py --port 9100

Endpoints:
    GET  /health
    POST /v1/chat/completions   (also /chat/completions)

Behavior is selected by the model name:
    mock-slow   -> 2s latency, then normal answer
    mock-429    -> HTTP 429 with Retry-After: 1
    mock-500    -> HTTP 500
    mock-401    -> HTTP 401 (must NOT be retried)
    other       -> normal answer (stream or non-stream)
"""

from __future__ import annotations

import argparse
import json
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


def estimate_tokens(text: str) -> int:
    """Very rough token estimate for a demo; never use this for real billing."""
    return max(1, len(text) // 4)


class MockHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _send_json(self, status: int, payload: dict[str, Any], headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
        if self.path == "/health":
            self._send_json(200, {"ok": True, "service": "mock-upstream"})
        else:
            self._send_json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        if self.path not in ("/v1/chat/completions", "/chat/completions"):
            self._send_json(404, {"error": {"message": "not found"}})
            return

        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            req = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            self._send_json(400, {"error": {"message": "invalid json"}})
            return

        model = str(req.get("model", "mock-model"))
        messages = req.get("messages", [])
        stream = bool(req.get("stream", False))

        text = " ".join(
            str(m.get("content", ""))
            for m in messages
            if isinstance(m, dict) and m.get("content") is not None
        )
        prompt_tokens = estimate_tokens(text)

        if model == "mock-429":
            self._send_json(
                429,
                {"error": {"message": "rate limited", "type": "rate_limit_error"}},
                {"Retry-After": "1"},
            )
            return
        if model == "mock-401":
            self._send_json(401, {"error": {"message": "bad key", "type": "authentication_error"}})
            return
        if model == "mock-500":
            self._send_json(500, {"error": {"message": "upstream error", "type": "server_error"}})
            return

        if model == "mock-slow":
            time.sleep(2.0)
        elif getattr(self.server, "latency_ms", 0):
            time.sleep(self.server.latency_ms / 1000.0)

        reply = f"[mock:{model}] 收到 {len(messages)} 条消息，回复用于演示流式与计费。"
        completion_tokens = estimate_tokens(reply)
        usage = {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
        }
        chat_id = "chatcmpl-" + uuid.uuid4().hex[:12]

        if not stream:
            self._send_json(
                200,
                {
                    "id": chat_id,
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": model,
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": reply},
                            "finish_reason": "stop",
                        }
                    ],
                    "usage": usage,
                },
            )
            return

        self.close_connection = True
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        self.end_headers()

        try:
            pieces = [reply[i : i + 6] for i in range(0, len(reply), 6)] or [""]
            for piece in pieces:
                chunk = {
                    "id": chat_id,
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": model,
                    "choices": [
                        {"index": 0, "delta": {"content": piece}, "finish_reason": None}
                    ],
                }
                self.wfile.write(
                    f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode("utf-8")
                )
                self.wfile.flush()
                delay_ms = getattr(self.server, "chunk_delay_ms", 20)
                if delay_ms:
                    time.sleep(delay_ms / 1000.0)

            final = {
                "id": chat_id,
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "model": model,
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                "usage": usage,
            }
            self.wfile.write(
                f"data: {json.dumps(final, ensure_ascii=False)}\n\n".encode("utf-8")
            )
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            # Client disconnected; nothing else to do in the mock.
            pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Mock OpenAI-compatible upstream")
    parser.add_argument("--port", type=int, default=9100)
    parser.add_argument("--latency-ms", type=int, default=0, help="extra latency for normal requests")
    parser.add_argument("--chunk-delay-ms", type=int, default=20, help="delay between SSE chunks")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), MockHandler)
    server.allow_reuse_address = True
    server.latency_ms = args.latency_ms
    server.chunk_delay_ms = args.chunk_delay_ms
    server.verbose = args.verbose
    print(f"mock upstream listening on http://127.0.0.1:{args.port}")
    print("models: mock-slow, mock-429, mock-500, mock-401, anything else")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
