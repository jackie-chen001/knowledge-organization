"""小云平台 V1 gateway: rate limit + token reserve/settle + SSE relay + retries."""

from __future__ import annotations

import http.client
import json
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from lib.ledger import Ledger
from lib.rate_limit import TenantRateLimiter
from lib.trace import Trace, TraceStore, new_trace_id, parse_traceparent


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def estimate_prompt_tokens(messages: Any) -> int:
    total = 0
    if isinstance(messages, list):
        for m in messages:
            if isinstance(m, dict):
                total += estimate_tokens(str(m.get("content", "")))
    return max(1, total)


def parse_retry_after(value: str | None, default: float = 1.0) -> float:
    try:
        return max(0.0, float(value)) if value else default
    except ValueError:
        return default


class Stats:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.data: dict[str, int] = {
            "requests": 0, "rate_limited": 0, "reserve_failed": 0,
            "upstream_429": 0, "upstream_5xx": 0, "retries": 0,
            "stream_errors": 0, "settled_tokens": 0,
        }

    def add(self, key: str, n: int = 1) -> None:
        with self._lock:
            self.data[key] = self.data.get(key, 0) + n

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return dict(self.data)


class GatewayHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)

    def _json(self, status: int, payload: dict[str, Any], headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        if getattr(self, "trace_id", None):
            self.send_header("X-Trace-Id", self.trace_id)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _send_raw(self, status: int, body: bytes, content_type: str,
                  headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        if getattr(self, "trace_id", None):
            self.send_header("X-Trace-Id", self.trace_id)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._json(200, {"ok": True, "service": "gateway", "upstream": self.server.upstream})
        elif self.path == "/stats":
            self._json(200, self.server.stats.snapshot())
        elif self.path.startswith("/api/balance/"):
            tenant = self.path.split("/", 3)[3]
            self._json(200, {"tenant": tenant, "balance": self.server.ledger.balance(tenant)})
        elif self.path.startswith("/api/traces/"):
            trace_id = self.path.split("/", 3)[3]
            self._json(200, {"trace_id": trace_id, "spans": self.server.trace_store.list(trace_id)})
        elif self.path == "/metrics":
            stats = self.server.stats.snapshot()
            lines = ["# TYPE xiaoyun_gateway_requests_total counter",
                     f"xiaoyun_gateway_requests_total {stats.get('requests', 0)}",
                     "# TYPE xiaoyun_gateway_rate_limited_total counter",
                     f"xiaoyun_gateway_rate_limited_total {stats.get('rate_limited', 0)}",
                     "# TYPE xiaoyun_gateway_retries_total counter",
                     f"xiaoyun_gateway_retries_total {stats.get('retries', 0)}",
                     "# TYPE xiaoyun_gateway_settled_tokens_total counter",
                     f"xiaoyun_gateway_settled_tokens_total {stats.get('settled_tokens', 0)}"]
            self._send_raw(200, ("\n".join(lines) + "\n").encode("utf-8"),
                           "text/plain; version=0.0.4; charset=utf-8")
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:  # noqa: N802
        self.close_connection = True
        self.trace_id = (
            parse_traceparent(self.headers.get("traceparent"))
            or self.headers.get("X-Trace-Id")
            or new_trace_id()
        )
        self.trace = Trace(self.trace_id, self.server.trace_store)
        tenant = self.headers.get("X-Tenant") or "demo"
        with self.trace.span("gateway.request", tenant=tenant, path=self.path):
            self._do_post()

    def _do_post(self) -> None:  # noqa: N802
        if self.path not in ("/v1/chat/completions", "/chat/completions"):
            self._json(404, {"error": {"message": "not found"}})
            return
        self.close_connection = True
        self.server.stats.add("requests")

        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length)
        try:
            req = json.loads(raw or b"{}")
        except json.JSONDecodeError:
            self._json(400, {"error": {"message": "invalid json"}})
            return

        tenant = self.headers.get("X-Tenant") or "demo"
        request_id = self.headers.get("X-Request-Id") or "req-" + uuid.uuid4().hex[:12]
        is_stream = bool(req.get("stream", False))
        prompt_estimate = estimate_prompt_tokens(req.get("messages", []))
        max_tokens = int(req.get("max_tokens", 64) or 64)
        estimate = prompt_estimate + max(1, max_tokens)

        # Demo convenience: first request creates a demo account with credit.
        self.server.ledger.ensure_account(tenant, 100000)

        with self.trace.span("auth.rate_limit", tenant=tenant):
            allowed, retry_after = self.server.limiter.allow(tenant)
        if not allowed:
            self.server.stats.add("rate_limited")
            self._json(429, {"error": {"message": f"rate limited for tenant {tenant}",
                                       "type": "rate_limit_error"}},
                       {"Retry-After": str(int(retry_after))})
            return

        with self.trace.span("quota.reserve", tenant=tenant, estimate=estimate):
            reserved = self.server.ledger.reserve(tenant, request_id, estimate)
        if not reserved.get("ok"):
            self.server.stats.add("reserve_failed")
            reason = reserved.get("reason", "reserve_failed")
            self._json(429 if reason == "insufficient_quota" else 409,
                       {"error": {"message": reason, "type": reason}})
            return
        if reserved.get("duplicate"):
            self._json(409, {"error": {"message": "duplicate request_id", "type": "duplicate_request"}})
            return

        upstream = urlsplit(self.server.upstream)
        conn_cls: type[http.client.HTTPConnection] = (
            http.client.HTTPSConnection if upstream.scheme == "https" else http.client.HTTPConnection
        )
        host = upstream.hostname or "127.0.0.1"
        port = upstream.port or (443 if upstream.scheme == "https" else 80)
        path = upstream.path.rstrip("/") + self.path
        headers = {"Content-Type": "application/json", "Content-Length": str(len(raw))}
        if self.headers.get("Authorization"):
            headers["Authorization"] = self.headers["Authorization"]  # type: ignore[assignment]

        for attempt in range(self.server.retries + 1):
            conn = conn_cls(host, port, timeout=self.server.timeout)
            try:
                with self.trace.span("upstream.call", attempt=attempt, model=str(req.get("model", ""))):
                    conn.request("POST", path, body=raw, headers=headers)
                    resp = conn.getresponse()
                status = resp.status
                content_type = resp.getheader("Content-Type", "application/json")
                if status == 200:
                    if is_stream:
                        self._relay_stream(resp, content_type, tenant, request_id, prompt_estimate)
                    else:
                        body = resp.read()
                        actual = self._usage_total(body, prompt_estimate + 8)
                        with self.trace.span("billing.settle", actual=actual):
                            self.server.ledger.settle(tenant, request_id, actual)
                        self.server.stats.add("settled_tokens", actual)
                        self._send_raw(200, body, content_type)
                    return

                body = resp.read()
                retry_after_header = resp.getheader("Retry-After")
                if status == 429:
                    self.server.stats.add("upstream_429")
                    retry_delay = parse_retry_after(retry_after_header)
                elif status in (500, 502, 503, 504):
                    self.server.stats.add("upstream_5xx")
                    retry_delay = 0.2 * (2 ** attempt)
                else:
                    self.server.ledger.release(tenant, request_id)
                    self._send_raw(status, body, content_type)
                    return

                if attempt < self.server.retries:
                    self.server.stats.add("retries")
                    time.sleep(min(retry_delay, 5.0))
                    continue
                self.server.ledger.release(tenant, request_id)
                extra = {"Retry-After": retry_after_header} if retry_after_header else None
                self._send_raw(status, body, content_type, extra)
                return
            except (http.client.HTTPException, OSError) as exc:
                if attempt < self.server.retries:
                    self.server.stats.add("retries")
                    time.sleep(min(0.2 * (2 ** attempt), 5.0))
                    continue
                self.server.ledger.release(tenant, request_id)
                self._json(502, {"error": {"message": f"upstream error: {exc}", "type": "bad_gateway"}})
                return
            finally:
                conn.close()

    def _usage_total(self, body: bytes, fallback: int) -> int:
        try:
            obj = json.loads(body)
            usage = obj.get("usage") if isinstance(obj, dict) else None
            if isinstance(usage, dict) and usage.get("total_tokens"):
                return int(usage["total_tokens"])
        except Exception:
            pass
        return max(1, fallback)

    def _relay_stream(self, resp: http.client.HTTPResponse, content_type: str,
                      tenant: str, request_id: str, prompt_estimate: int) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        if getattr(self, "trace_id", None):
            self.send_header("X-Trace-Id", self.trace_id)
        self.send_header("Connection", "close")
        self.end_headers()
        usage: dict[str, Any] | None = None
        pieces: list[str] = []
        try:
            while True:
                line = resp.readline()
                if not line:
                    break
                try:
                    self.wfile.write(line)
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    # Client went away. We still settle based on what we know.
                    break
                stripped = line.strip()
                if stripped.startswith(b"data:"):
                    data = stripped[5:].strip()
                    if data == b"[DONE]":
                        continue
                    try:
                        chunk = json.loads(data)
                    except Exception:
                        continue
                    if isinstance(chunk, dict):
                        if isinstance(chunk.get("usage"), dict):
                            usage = chunk["usage"]
                        for choice in chunk.get("choices", []):
                            delta = choice.get("delta") if isinstance(choice, dict) else None
                            if isinstance(delta, dict) and delta.get("content"):
                                pieces.append(str(delta["content"]))
        except (http.client.HTTPException, OSError):
            self.server.stats.add("stream_errors")
            try:
                self.wfile.write(b'data: {"error":{"message":"upstream stream interrupted","type":"stream_error"}}\n\n')
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass

        if isinstance(usage, dict) and usage.get("total_tokens"):
            actual = int(usage["total_tokens"])
        else:
            actual = prompt_estimate + estimate_tokens("".join(pieces))
        with self.trace.span("billing.settle", actual=actual):
            self.server.ledger.settle(tenant, request_id, actual)
        self.server.stats.add("settled_tokens", actual)


def make_server(
    port: int = 9200,
    upstream: str = "http://127.0.0.1:9100",
    db_path: str = "xiaoyun.db",
    rpm: int = 60,
    retries: int = 2,
    timeout: float = 10.0,
    ledger: Ledger | None = None,
    limiter: TenantRateLimiter | None = None,
    verbose: bool = False,
) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", port), GatewayHandler)
    server.allow_reuse_address = True
    server.upstream = upstream
    server.ledger = ledger or Ledger(db_path)
    server.limiter = limiter or TenantRateLimiter(rpm)
    server.retries = retries
    server.timeout = timeout
    server.stats = Stats()
    server.trace_store = TraceStore(db_path)
    server.verbose = verbose
    return server
