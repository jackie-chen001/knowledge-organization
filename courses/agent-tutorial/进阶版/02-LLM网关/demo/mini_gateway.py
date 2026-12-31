#!/usr/bin/env python3
"""A tiny OpenAI-compatible gateway demo (pure standard library).

It demonstrates four things from the advanced textbook:
  1. SSE pass-through without buffering
  2. per-tenant in-process token-bucket rate limiting (demo only; not distributed)
  3. error classification: 401/402/400 are not retried; 429 respects Retry-After; 5xx retried
  4. streaming cancellation: when the client disconnects, the upstream connection is closed

Run:
    python3 mock_upstream.py --port 9100 &
    python3 mini_gateway.py --port 9200 --upstream http://127.0.0.1:9100 --rpm 60 --retries 2

Warning: this is a teaching demo. Production gateways need distributed state
(Redis Lua for rate limits, a database ledger for billing) and proper observability.
"""

from __future__ import annotations

import argparse
import http.client
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit


class TokenBucket:
    """In-process token bucket per tenant. NOT distributed: each process has its own."""

    def __init__(self, rpm: int) -> None:
        self.rpm = rpm
        self.rate = rpm / 60.0
        self.tokens = float(rpm)
        self.last = time.monotonic()
        self._lock = threading.Lock()

    def allow(self) -> tuple[bool, float]:
        if self.rpm <= 0:
            return True, 0.0
        with self._lock:
            now = time.monotonic()
            elapsed = now - self.last
            self.last = now
            self.tokens = min(float(self.rpm), self.tokens + elapsed * self.rate)
            if self.tokens >= 1.0:
                self.tokens -= 1.0
                return True, 0.0
            retry_after = (1.0 - self.tokens) / self.rate
            return False, max(1.0, math.ceil(retry_after))


class Stats:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.data = {
            "requests": 0,
            "rate_limited": 0,
            "retries": 0,
            "upstream_429": 0,
            "upstream_5xx": 0,
            "stream_errors": 0,
        }

    def inc(self, key: str) -> None:
        with self._lock:
            self.data[key] += 1

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return dict(self.data)


def parse_retry_after(value: str | None, default: float = 1.0) -> float:
    if not value:
        return default
    try:
        return max(0.0, float(value))
    except ValueError:
        # HTTP-date form is not needed for the demo; fall back to default.
        return default


class GatewayHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _send_json(
        self,
        status: int,
        payload: dict[str, Any],
        headers: dict[str, str] | None = None,
    ) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send_json(200, {"ok": True, "upstream": self.server.upstream})
        elif self.path == "/stats":
            self._send_json(200, self.server.stats.snapshot())
        else:
            self._send_json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        if self.path not in ("/v1/chat/completions", "/chat/completions"):
            self._send_json(404, {"error": {"message": "not found"}})
            return

        self.close_connection = True
        self.server.stats.inc("requests")
        tenant = self.headers.get("X-Tenant") or "anonymous"
        bucket = self.server.buckets.get(tenant)
        if bucket is None:
            bucket = TokenBucket(self.server.rpm)
            self.server.buckets[tenant] = bucket

        allowed, retry_after = bucket.allow()
        if not allowed:
            self.server.stats.inc("rate_limited")
            self._send_json(
                429,
                {"error": {"message": f"rate limited for tenant {tenant}", "type": "rate_limit_error"}},
                {"Retry-After": str(int(retry_after))},
            )
            return

        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            request_body = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            self._send_json(400, {"error": {"message": "invalid json"}})
            return
        is_stream = bool(request_body.get("stream", False))

        upstream = urlsplit(self.server.upstream)
        if upstream.scheme == "https":
            conn_cls: type[http.client.HTTPConnection] = http.client.HTTPSConnection
        else:
            conn_cls = http.client.HTTPConnection
        host = upstream.hostname or "127.0.0.1"
        port = upstream.port or (443 if upstream.scheme == "https" else 80)
        base_path = upstream.path.rstrip("/")
        path = base_path + self.path

        headers = {"Content-Type": "application/json", "Content-Length": str(len(raw))}
        if self.headers.get("Authorization"):
            headers["Authorization"] = self.headers["Authorization"]  # type: ignore[assignment]

        last_status: int | None = None
        last_body: bytes = b""
        last_headers: dict[str, str] = {}

        for attempt in range(self.server.retries + 1):
            conn = conn_cls(host, port, timeout=self.server.timeout)
            try:
                conn.request("POST", path, body=raw, headers=headers)
                resp = conn.getresponse()
                status = resp.status
                content_type = resp.getheader("Content-Type", "application/json")
                if status == 200:
                    if is_stream:
                        self._relay_stream(resp, content_type)
                    else:
                        body = resp.read()
                        self.send_response(200)
                        self.send_header("Content-Type", content_type)
                        self.send_header("Content-Length", str(len(body)))
                        self.send_header("Connection", "close")
                        self.end_headers()
                        self.wfile.write(body)
                    return

                body = resp.read()
                last_status, last_body = status, body
                last_headers = {"Content-Type": content_type}
                if status == 429:
                    self.server.stats.inc("upstream_429")
                    last_headers["Retry-After"] = resp.getheader("Retry-After", "1") or "1"
                    retry_delay = parse_retry_after(resp.getheader("Retry-After"))
                elif status in (500, 502, 503, 504):
                    self.server.stats.inc("upstream_5xx")
                    retry_delay = 0.2 * (2**attempt)
                else:
                    # 400/401/402/403/404: client/permission error, do not retry.
                    self._forward_json(status, body, last_headers)
                    return

                if attempt < self.server.retries:
                    self.server.stats.inc("retries")
                    time.sleep(min(retry_delay, 5.0))
                    continue

                self._forward_json(status, body, last_headers)
                return
            except (http.client.HTTPException, OSError) as exc:
                if attempt < self.server.retries:
                    self.server.stats.inc("retries")
                    time.sleep(min(0.2 * (2**attempt), 5.0))
                    continue
                self._send_json(
                    502,
                    {"error": {"message": f"upstream error: {exc}", "type": "bad_gateway"}},
                )
                return
            finally:
                conn.close()

        if last_status is not None:
            self._forward_json(last_status, last_body, last_headers)
        else:
            self._send_json(502, {"error": {"message": "upstream unavailable"}})

    def _forward_json(self, status: int, body: bytes, headers: dict[str, str]) -> None:
        self.send_response(status)
        self.send_header("Content-Type", headers.get("Content-Type", "application/json"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        if "Retry-After" in headers:
            self.send_header("Retry-After", headers["Retry-After"])
        self.end_headers()
        self.wfile.write(body)

    def _relay_stream(self, resp: http.client.HTTPResponse, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        self.end_headers()
        try:
            while True:
                chunk = resp.read1(1024)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            # Client went away: closing the upstream connection happens in finally upstream.
            return
        except (http.client.HTTPException, OSError):
            self.server.stats.inc("stream_errors")
            try:
                self.wfile.write(
                    b'data: {"error":{"message":"upstream stream interrupted","type":"stream_error"}}\n\n'
                )
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Tiny LLM gateway demo")
    parser.add_argument("--port", type=int, default=9200)
    parser.add_argument("--upstream", default="http://127.0.0.1:9100")
    parser.add_argument("--rpm", type=int, default=60, help="per-tenant requests per minute (0 = unlimited)")
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), GatewayHandler)
    server.allow_reuse_address = True
    server.upstream = args.upstream
    server.rpm = args.rpm
    server.retries = args.retries
    server.timeout = args.timeout
    server.verbose = args.verbose
    server.stats = Stats()
    server.buckets = {}
    print(f"mini gateway listening on http://127.0.0.1:{args.port}")
    print(f"upstream={args.upstream} rpm={args.rpm} retries={args.retries}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
