#!/usr/bin/env python3
"""Idempotency + Outbox + Idempotent Consumer demo (SQLite, standard library).

Run:
    python3 idempotency_outbox_demo.py
"""

from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import time


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, timeout=30.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def init_db(path: str) -> None:
    conn = connect(path)
    conn.executescript(
        """
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            amount INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at REAL NOT NULL
        );
        CREATE TABLE idempotency_keys (
            user_id TEXT NOT NULL,
            key TEXT NOT NULL,
            fingerprint TEXT NOT NULL,
            status TEXT NOT NULL,
            response_code INTEGER,
            response_body TEXT,
            created_at REAL NOT NULL,
            PRIMARY KEY (user_id, key)
        );
        CREATE TABLE outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aggregate_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            payload TEXT NOT NULL,
            published_at REAL
        );
        CREATE TABLE processed_messages (
            consumer TEXT NOT NULL,
            message_id TEXT NOT NULL,
            processed_at REAL NOT NULL,
            PRIMARY KEY (consumer, message_id)
        );
        """
    )
    conn.close()


def create_order(path: str, user_id: str, key: str, amount: int) -> tuple[int, dict]:
    """Returns (http_status, body). Same key + same payload replays response."""
    fingerprint = json.dumps({"amount": amount}, sort_keys=True)
    conn = connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT * FROM idempotency_keys WHERE user_id=? AND key=?", (user_id, key)
        ).fetchone()
        if row is not None:
            conn.execute("COMMIT")
            if row["fingerprint"] != fingerprint:
                return 422, {"error": "idempotency key reused with different payload"}
            if row["status"] == "completed":
                return int(row["response_code"]), json.loads(row["response_body"])
            return 409, {"error": "request in progress"}

        now = time.time()
        conn.execute(
            "INSERT INTO idempotency_keys(user_id, key, fingerprint, status, created_at) "
            "VALUES (?, ?, ?, 'in_progress', ?)",
            (user_id, key, fingerprint, now),
        )
        cur = conn.execute(
            "INSERT INTO orders(user_id, amount, status, created_at) VALUES (?, ?, 'created', ?)",
            (user_id, amount, now),
        )
        order_id = int(cur.lastrowid)
        conn.execute(
            "INSERT INTO outbox(aggregate_id, event_type, payload) VALUES (?, 'OrderCreated', ?)",
            (order_id, json.dumps({"order_id": order_id, "amount": amount})),
        )
        body = json.dumps({"order_id": order_id, "amount": amount})
        conn.execute(
            "UPDATE idempotency_keys SET status='completed', response_code=201, response_body=? "
            "WHERE user_id=? AND key=?",
            (body, user_id, key),
        )
        conn.execute("COMMIT")
        return 201, json.loads(body)
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def relay_once(path: str, crash_after_publish: bool = False) -> list[dict]:
    """Publish unpublished outbox rows; optionally crash before marking published."""
    conn = connect(path)
    events = []
    try:
        rows = conn.execute("SELECT * FROM outbox WHERE published_at IS NULL ORDER BY id").fetchall()
        for row in rows:
            event = {"message_id": f"outbox-{row['id']}", "type": row["event_type"],
                     "payload": json.loads(row["payload"])}
            events.append(event)
            if crash_after_publish:
                # Simulate crash after publishing, before marking published.
                conn.close()
                return events
            conn.execute("UPDATE outbox SET published_at=? WHERE id=?", (time.time(), row["id"]))
        return events
    finally:
        try:
            conn.close()
        except Exception:
            pass


def consume(path: str, consumer: str, event: dict) -> bool:
    """Idempotent consumer: unique(consumer, message_id) in same transaction as side effect."""
    conn = connect(path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        cur = conn.execute(
            "INSERT OR IGNORE INTO processed_messages(consumer, message_id, processed_at) VALUES (?, ?, ?)",
            (consumer, event["message_id"], time.time()),
        )
        if cur.rowcount == 0:
            conn.execute("COMMIT")
            return False
        # Business side effect would go here (e.g., update inventory / send email).
        conn.execute("COMMIT")
        return True
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def main() -> None:
    fd, path = tempfile.mkstemp(prefix="idem_outbox_", suffix=".sqlite3")
    os.close(fd)
    try:
        init_db(path)
        print("== 1. 同 request_id 发 10 次，只创建 1 个订单 ==")
        results = [create_order(path, "u1", "req-1", 100)[0] for _ in range(10)]
        print("status codes:", results)
        conn = connect(path)
        print("orders:", conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
              "outbox:", conn.execute("SELECT COUNT(*) FROM outbox").fetchone()[0])
        conn.close()

        print("== 2. 同 key 改 payload -> 422 ==")
        print(create_order(path, "u1", "req-1", 999))

        print("== 3. 回滚场景：事务内失败，orders/outbox 都不留下 ==")
        conn = connect(path)
        try:
            conn.execute("BEGIN")
            conn.execute("INSERT INTO orders(user_id, amount, status, created_at) VALUES ('u2', 50, 'created', 0)")
            conn.execute("INSERT INTO outbox(aggregate_id, event_type, payload) VALUES (999, 'X', '{}')")
            conn.execute("ROLLBACK")
        finally:
            conn.close()
        conn = connect(path)
        print("u2 orders:", conn.execute("SELECT COUNT(*) FROM orders WHERE user_id='u2'").fetchone()[0],
              "orphan outbox:", conn.execute("SELECT COUNT(*) FROM outbox WHERE aggregate_id=999").fetchone()[0])
        conn.close()

        print("== 4. relay 发布后崩溃 -> 重启重复发布；消费者幂等 ==")
        first = relay_once(path, crash_after_publish=True)
        second = relay_once(path)
        print("first publish:", len(first), "second publish:", len(second), "same message:",
              first[0]["message_id"] == second[0]["message_id"])
        applied = [consume(path, "billing", e) for e in first + second]
        print("side effects applied:", sum(1 for x in applied if x), "(duplicate delivery ignored)")
    finally:
        for suffix in ("", "-wal", "-shm"):
            try:
                os.remove(path + suffix)
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    main()
