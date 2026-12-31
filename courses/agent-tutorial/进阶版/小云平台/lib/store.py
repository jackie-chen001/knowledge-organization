"""Sessions, messages and session leases with fencing versions.

The lease is the fast path (who may write now). The fencing version is the
correctness check: a stale writer that wakes up after its lease expired is
rejected when it tries to append with an old fence_version.
"""

from __future__ import annotations

import sqlite3
import time
import uuid
from typing import Any


class SessionStore:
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
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    lease_owner TEXT,
                    lease_expiry REAL,
                    fence_version INTEGER NOT NULL DEFAULT 0,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    tenant_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    fence_version INTEGER NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_messages_session
                    ON messages(tenant_id, session_id, id);
                """
            )
        finally:
            conn.close()

    def create_session(self, tenant_id: str, title: str = "新会话") -> str:
        session_id = "sess-" + uuid.uuid4().hex[:12]
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO sessions(id, tenant_id, title, created_at) VALUES (?, ?, ?, ?)",
                (session_id, tenant_id, title, time.time()),
            )
            return session_id
        finally:
            conn.close()

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def acquire_lease(self, session_id: str, owner: str, ttl: float = 5.0) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return None
            now = time.time()
            valid = row["lease_expiry"] is not None and row["lease_expiry"] > now
            if valid and row["lease_owner"] != owner:
                conn.execute("ROLLBACK")
                return None
            if valid and row["lease_owner"] == owner:
                version = int(row["fence_version"])
            else:
                version = int(row["fence_version"]) + 1
            conn.execute(
                "UPDATE sessions SET lease_owner = ?, lease_expiry = ?, fence_version = ? "
                "WHERE id = ?",
                (owner, now + ttl, version, session_id),
            )
            conn.execute("COMMIT")
            return {"session_id": session_id, "owner": owner, "fence_version": version,
                    "lease_expiry": now + ttl}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def release_lease(self, session_id: str, owner: str, fence_version: int) -> bool:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute(
                "UPDATE sessions SET lease_owner = NULL, lease_expiry = NULL "
                "WHERE id = ? AND lease_owner = ? AND fence_version = ?",
                (session_id, owner, fence_version),
            )
            conn.execute("COMMIT")
            return cur.rowcount == 1
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def append_message(
        self,
        session_id: str,
        tenant_id: str,
        role: str,
        content: str,
        fence_version: int,
    ) -> dict[str, Any]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT tenant_id, fence_version FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "session_not_found"}
            if row["tenant_id"] != tenant_id:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "tenant_mismatch"}
            if int(row["fence_version"]) != int(fence_version):
                conn.execute("ROLLBACK")
                return {
                    "ok": False,
                    "reason": "stale_fence",
                    "current_fence_version": int(row["fence_version"]),
                }
            cur = conn.execute(
                "INSERT INTO messages(session_id, tenant_id, role, content, fence_version, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, tenant_id, role, content, fence_version, time.time()),
            )
            conn.execute("COMMIT")
            return {"ok": True, "message_id": cur.lastrowid, "fence_version": fence_version}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def list_messages(self, session_id: str, tenant_id: str) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT id, role, content, fence_version, created_at FROM messages "
                "WHERE session_id = ? AND tenant_id = ? ORDER BY id",
                (session_id, tenant_id),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
