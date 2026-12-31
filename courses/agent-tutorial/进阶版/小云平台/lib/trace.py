"""Tiny tracing helper + SQLite span store (V5 teaching slice).

Not a replacement for OpenTelemetry: it demonstrates trace_id / span_id /
parent_id / duration / attributes and W3C traceparent parsing so the gateway
and orchestrator can return an X-Trace-Id and expose GET /api/traces/{id}.
"""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from typing import Any, Iterator


def new_trace_id() -> str:
    return uuid.uuid4().hex


def parse_traceparent(header: str | None) -> str | None:
    """Parse W3C traceparent: 00-<32 hex trace_id>-<16 hex span_id>-<flags>."""
    if not header:
        return None
    parts = header.strip().split("-")
    if len(parts) >= 4 and len(parts[1]) == 32:
        return parts[1].lower()
    return None


class TraceStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 30000")
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS trace_spans (
                    trace_id TEXT NOT NULL,
                    span_id TEXT NOT NULL,
                    parent_id TEXT,
                    name TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    attributes TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_trace_spans_trace
                    ON trace_spans(trace_id, created_at);
                """
            )
        finally:
            conn.close()

    def add(self, trace_id: str, span_id: str, parent_id: str | None, name: str,
            duration_ms: float, attributes: dict[str, Any]) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO trace_spans(trace_id, span_id, parent_id, name, duration_ms, attributes, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (trace_id, span_id, parent_id, name, round(duration_ms, 3),
                 json.dumps(attributes, ensure_ascii=False), time.time()),
            )
        finally:
            conn.close()

    def list(self, trace_id: str) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT trace_id, span_id, parent_id, name, duration_ms, attributes, created_at "
                "FROM trace_spans WHERE trace_id = ? ORDER BY created_at, rowid",
                (trace_id,),
            ).fetchall()
            result = []
            for row in rows:
                item = dict(row)
                item["attributes"] = json.loads(item["attributes"])
                result.append(item)
            return result
        finally:
            conn.close()


class Trace:
    """Per-request span recorder; keeps a small stack for parent/child nesting."""

    def __init__(self, trace_id: str, store: TraceStore | None = None) -> None:
        self.trace_id = trace_id
        self.store = store
        self._stack: list[str] = []

    @contextmanager
    def span(self, name: str, **attributes: Any) -> Iterator[str]:
        parent_id = self._stack[-1] if self._stack else None
        span_id = uuid.uuid4().hex[:8]
        self._stack.append(span_id)
        start = time.perf_counter()
        try:
            yield span_id
        finally:
            self._stack.pop()
            if self.store is not None:
                duration_ms = (time.perf_counter() - start) * 1000.0
                self.store.add(self.trace_id, span_id, parent_id, name, duration_ms, attributes)
