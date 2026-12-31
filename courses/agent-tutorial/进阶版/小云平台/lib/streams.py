"""Resumable stream event store (SSE with Last-Event-ID semantics).

Every event has a monotonically increasing integer `seq` per stream.
Clients reconnect with the last seq they saw; the server replays events after it.

Production note: use Redis Streams / Kafka / a database table with retention;
this SQLite version is for local teaching.
"""

from __future__ import annotations

import json
import sqlite3
import time
from typing import Any


class EventStore:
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
                CREATE TABLE IF NOT EXISTS stream_events (
                    stream_id TEXT NOT NULL,
                    seq INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    data TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    PRIMARY KEY (stream_id, seq)
                );
                """
            )
        finally:
            conn.close()

    def append(self, stream_id: str, event_type: str, data: dict[str, Any]) -> int:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT COALESCE(MAX(seq), 0) AS max_seq FROM stream_events WHERE stream_id = ?",
                (stream_id,),
            ).fetchone()
            seq = int(row["max_seq"]) + 1
            conn.execute(
                "INSERT INTO stream_events(stream_id, seq, event_type, data, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (stream_id, seq, event_type, json.dumps(data, ensure_ascii=False), time.time()),
            )
            conn.execute("COMMIT")
            return seq
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def replay(self, stream_id: str, after_seq: int = 0) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT seq, event_type, data, created_at FROM stream_events "
                "WHERE stream_id = ? AND seq > ? ORDER BY seq",
                (stream_id, after_seq),
            ).fetchall()
            return [
                {
                    "seq": int(row["seq"]),
                    "event_type": row["event_type"],
                    "data": json.loads(row["data"]),
                    "created_at": row["created_at"],
                }
                for row in rows
            ]
        finally:
            conn.close()

    @staticmethod
    def format_sse(event: dict[str, Any]) -> bytes:
        payload = json.dumps(event["data"], ensure_ascii=False)
        return (
            f"id: {event['seq']}\n"
            f"event: {event['event_type']}\n"
            f"data: {payload}\n\n"
        ).encode("utf-8")
