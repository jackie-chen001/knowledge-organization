"""SQLite-backed token ledger for the zero-dependency 小云平台 demo.

Why a ledger instead of a single `balance` column?
  - reservation (pre-authorize) and settlement (actual usage) are separate steps;
  - every balance change has an auditable entry;
  - duplicate callbacks are idempotent by request_id.

Production note: use Postgres + a proper transaction isolation level; this SQLite
version is for teaching and local demos.
"""

from __future__ import annotations

import sqlite3
import time
from typing import Any


class Ledger:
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
                CREATE TABLE IF NOT EXISTS accounts (
                    tenant_id TEXT PRIMARY KEY,
                    available INTEGER NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reservations (
                    request_id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    reserved INTEGER NOT NULL,
                    actual INTEGER,
                    status TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS ledger_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_id TEXT NOT NULL,
                    request_id TEXT,
                    entry_type TEXT NOT NULL,
                    amount INTEGER NOT NULL,
                    created_at REAL NOT NULL,
                    meta TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_ledger_tenant
                    ON ledger_entries(tenant_id, id);
                """
            )
        finally:
            conn.close()

    def ensure_account(self, tenant_id: str, initial: int = 100000) -> None:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute(
                "INSERT OR IGNORE INTO accounts(tenant_id, available, created_at) VALUES (?, ?, ?)",
                (tenant_id, initial, time.time()),
            )
            if cur.rowcount == 1:
                conn.execute(
                    "INSERT INTO ledger_entries(tenant_id, request_id, entry_type, amount, created_at, meta) "
                    "VALUES (?, NULL, 'topup', ?, ?, ?)",
                    (tenant_id, initial, time.time(), "initial demo credit"),
                )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def balance(self, tenant_id: str) -> int:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT available FROM accounts WHERE tenant_id = ?", (tenant_id,)
            ).fetchone()
            return int(row["available"]) if row else 0
        finally:
            conn.close()

    def reserve(self, tenant_id: str, request_id: str, amount: int) -> dict[str, Any]:
        if amount <= 0:
            amount = 1
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute(
                "SELECT * FROM reservations WHERE request_id = ?", (request_id,)
            ).fetchone()
            if existing is not None:
                conn.execute("COMMIT")
                if existing["tenant_id"] != tenant_id:
                    return {"ok": False, "reason": "idempotency_conflict"}
                return {
                    "ok": existing["status"] == "reserved",
                    "duplicate": True,
                    "status": existing["status"],
                    "reserved": int(existing["reserved"]),
                }

            cur = conn.execute(
                "UPDATE accounts SET available = available - ? "
                "WHERE tenant_id = ? AND available >= ?",
                (amount, tenant_id, amount),
            )
            if cur.rowcount == 0:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "insufficient_quota"}

            now = time.time()
            conn.execute(
                "INSERT INTO reservations(request_id, tenant_id, reserved, status, created_at, updated_at) "
                "VALUES (?, ?, ?, 'reserved', ?, ?)",
                (request_id, tenant_id, amount, now, now),
            )
            conn.execute(
                "INSERT INTO ledger_entries(tenant_id, request_id, entry_type, amount, created_at, meta) "
                "VALUES (?, ?, 'reserve', ?, ?, ?)",
                (tenant_id, request_id, -amount, now, f"reserved={amount}"),
            )
            conn.execute("COMMIT")
            return {"ok": True, "reserved": amount, "request_id": request_id}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def settle(self, tenant_id: str, request_id: str, actual: int) -> dict[str, Any]:
        if actual < 0:
            actual = 0
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM reservations WHERE request_id = ?", (request_id,)
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "unknown_request"}
            if row["tenant_id"] != tenant_id:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "idempotency_conflict"}
            if row["status"] == "settled":
                conn.execute("COMMIT")
                return {"ok": True, "duplicate": True, "actual": int(row["actual"])}
            if row["status"] != "reserved":
                conn.execute("COMMIT")
                return {"ok": False, "reason": f"invalid_status:{row['status']}"}

            reserved = int(row["reserved"])
            delta = reserved - actual  # positive: refund; negative: extra charge
            now = time.time()
            conn.execute(
                "UPDATE accounts SET available = available + ? WHERE tenant_id = ?",
                (delta, tenant_id),
            )
            conn.execute(
                "UPDATE reservations SET actual = ?, status = 'settled', updated_at = ? "
                "WHERE request_id = ?",
                (actual, now, request_id),
            )
            conn.execute(
                "INSERT INTO ledger_entries(tenant_id, request_id, entry_type, amount, created_at, meta) "
                "VALUES (?, ?, 'settle', ?, ?, ?)",
                (tenant_id, request_id, delta, now, f"actual={actual},reserved={reserved}"),
            )
            conn.execute("COMMIT")
            return {"ok": True, "actual": actual, "delta": delta}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def release(self, tenant_id: str, request_id: str) -> dict[str, Any]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM reservations WHERE request_id = ?", (request_id,)
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "unknown_request"}
            if row["tenant_id"] != tenant_id:
                conn.execute("ROLLBACK")
                return {"ok": False, "reason": "idempotency_conflict"}
            if row["status"] == "released":
                conn.execute("COMMIT")
                return {"ok": True, "duplicate": True}
            if row["status"] != "reserved":
                conn.execute("COMMIT")
                return {"ok": False, "reason": f"invalid_status:{row['status']}"}

            reserved = int(row["reserved"])
            now = time.time()
            conn.execute(
                "UPDATE accounts SET available = available + ? WHERE tenant_id = ?",
                (reserved, tenant_id),
            )
            conn.execute(
                "UPDATE reservations SET status = 'released', updated_at = ? WHERE request_id = ?",
                (now, request_id),
            )
            conn.execute(
                "INSERT INTO ledger_entries(tenant_id, request_id, entry_type, amount, created_at, meta) "
                "VALUES (?, ?, 'release', ?, ?, ?)",
                (tenant_id, request_id, reserved, now, "released"),
            )
            conn.execute("COMMIT")
            return {"ok": True, "released": reserved}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def entries(self, tenant_id: str) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM ledger_entries WHERE tenant_id = ? ORDER BY id",
                (tenant_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
