"""SQLite job queue with lease/ack/retry/DLQ semantics.

Demonstrates:
  - at-least-once delivery: a worker claims a job with a lease, then acks;
  - lease expiry: if the worker dies, reap_expired() requeues the job;
  - max attempts -> dead letter queue;
  - duplicate delivery is possible, so consumers must be idempotent.

Production note: use Redis Streams / NATS JetStream / RabbitMQ / Kafka / SQS.
"""

from __future__ import annotations

import json
import sqlite3
import time
from typing import Any


class JobQueue:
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
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    queue TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    max_attempts INTEGER NOT NULL DEFAULT 3,
                    available_at REAL NOT NULL,
                    lease_owner TEXT,
                    lease_expiry REAL,
                    last_error TEXT,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_jobs_claim
                    ON jobs(queue, status, available_at, id);
                """
            )
        finally:
            conn.close()

    def enqueue(self, queue: str, payload: dict[str, Any], max_attempts: int = 3) -> int:
        now = time.time()
        conn = self._connect()
        try:
            cur = conn.execute(
                "INSERT INTO jobs(queue, payload, status, max_attempts, available_at, created_at, updated_at) "
                "VALUES (?, ?, 'queued', ?, ?, ?, ?)",
                (queue, json.dumps(payload, ensure_ascii=False), max_attempts, now, now, now),
            )
            return int(cur.lastrowid)
        finally:
            conn.close()

    def claim(self, queue: str, worker_id: str, lease_seconds: float = 5.0) -> dict[str, Any] | None:
        now = time.time()
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM jobs WHERE queue = ? AND status = 'queued' AND available_at <= ? "
                "ORDER BY id LIMIT 1",
                (queue, now),
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return None
            attempts = int(row["attempts"]) + 1
            conn.execute(
                "UPDATE jobs SET status = 'running', attempts = ?, lease_owner = ?, "
                "lease_expiry = ?, updated_at = ? WHERE id = ?",
                (attempts, worker_id, now + lease_seconds, now, row["id"]),
            )
            conn.execute("COMMIT")
            job = dict(row)
            job["attempts"] = attempts
            job["status"] = "running"
            job["lease_owner"] = worker_id
            job["lease_expiry"] = now + lease_seconds
            job["payload"] = json.loads(job["payload"])
            return job
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def heartbeat(self, job_id: int, worker_id: str, lease_seconds: float = 5.0) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute(
                "UPDATE jobs SET lease_expiry = ?, updated_at = ? "
                "WHERE id = ? AND status = 'running' AND lease_owner = ?",
                (time.time() + lease_seconds, time.time(), job_id, worker_id),
            )
            return cur.rowcount == 1
        finally:
            conn.close()

    def ack(self, job_id: int, worker_id: str) -> bool:
        conn = self._connect()
        try:
            cur = conn.execute(
                "UPDATE jobs SET status = 'done', lease_owner = NULL, lease_expiry = NULL, "
                "updated_at = ? WHERE id = ? AND status = 'running' AND lease_owner = ?",
                (time.time(), job_id, worker_id),
            )
            return cur.rowcount == 1
        finally:
            conn.close()

    def fail(self, job_id: int, worker_id: str, error: str = "") -> str:
        now = time.time()
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM jobs WHERE id = ? AND status = 'running' AND lease_owner = ?",
                (job_id, worker_id),
            ).fetchone()
            if row is None:
                conn.execute("ROLLBACK")
                return "not_found"
            if int(row["attempts"]) >= int(row["max_attempts"]):
                status = "dead"
                conn.execute(
                    "UPDATE jobs SET status = 'dead', lease_owner = NULL, lease_expiry = NULL, "
                    "last_error = ?, updated_at = ? WHERE id = ?",
                    (error, now, job_id),
                )
            else:
                status = "queued"
                backoff = 0.2 * int(row["attempts"])
                conn.execute(
                    "UPDATE jobs SET status = 'queued', available_at = ?, lease_owner = NULL, "
                    "lease_expiry = NULL, last_error = ?, updated_at = ? WHERE id = ?",
                    (now + backoff, error, now, job_id),
                )
            conn.execute("COMMIT")
            return status
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def reap_expired(self) -> dict[str, int]:
        now = time.time()
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            rows = conn.execute(
                "SELECT * FROM jobs WHERE status = 'running' AND lease_expiry IS NOT NULL "
                "AND lease_expiry < ?",
                (now,),
            ).fetchall()
            requeued = 0
            dead = 0
            for row in rows:
                if int(row["attempts"]) >= int(row["max_attempts"]):
                    conn.execute(
                        "UPDATE jobs SET status = 'dead', lease_owner = NULL, lease_expiry = NULL, "
                        "last_error = 'lease_expired', updated_at = ? WHERE id = ?",
                        (now, row["id"]),
                    )
                    dead += 1
                else:
                    conn.execute(
                        "UPDATE jobs SET status = 'queued', available_at = ?, lease_owner = NULL, "
                        "lease_expiry = NULL, last_error = 'lease_expired', updated_at = ? WHERE id = ?",
                        (now, now, row["id"]),
                    )
                    requeued += 1
            conn.execute("COMMIT")
            return {"requeued": requeued, "dead": dead}
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def stats(self) -> dict[str, int]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT status, COUNT(*) AS n FROM jobs GROUP BY status"
            ).fetchall()
            return {row["status"]: int(row["n"]) for row in rows}
        finally:
            conn.close()
