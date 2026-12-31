#!/usr/bin/env python3
"""SQLite index / EXPLAIN QUERY PLAN demo (standard library).

Run:
    python3 sqlite_index_demo.py
"""

from __future__ import annotations

import os
import sqlite3
import tempfile
import time


def explain(conn: sqlite3.Connection, sql: str) -> str:
    rows = conn.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
    return " | ".join(str(r[-1]) for r in rows)


def timed(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> float:
    t = time.perf_counter()
    conn.execute(sql, params).fetchall()
    return (time.perf_counter() - t) * 1000


def main() -> None:
    fd, path = tempfile.mkstemp(prefix="sqlite_index_", suffix=".db")
    os.close(fd)
    try:
        conn = sqlite3.connect(path)
        conn.executescript(
            """
            CREATE TABLE orders (
              id INTEGER PRIMARY KEY,
              tenant_id INTEGER NOT NULL,
              status TEXT NOT NULL,
              email TEXT COLLATE NOCASE,
              created_at TEXT NOT NULL,
              amount INTEGER
            );
            """
        )
        n = 50_000
        conn.executemany(
            "INSERT INTO orders(id, tenant_id, status, email, created_at, amount) VALUES (?,?,?,?,?,?)",
            ((i, i % 50, "open" if i % 10 else "paid", f"u{i}@ex.com",
              f"2026-01-{1 + (i % 28):02d}", i % 1000) for i in range(1, n + 1)),
        )
        conn.commit()

        queries = [
            ("tenant + order", "SELECT * FROM orders WHERE tenant_id = 7 ORDER BY created_at DESC LIMIT 20", ()),
            ("email prefix", "SELECT * FROM orders WHERE email LIKE 'u123%'", ()),
            ("email exact", "SELECT id FROM orders WHERE email = 'u123@ex.com'", ()),
            ("prefix wildcard", "SELECT id FROM orders WHERE email LIKE '%@ex.com'", ()),
        ]
        print("== BEFORE index ==")
        for name, q, params in queries:
            print(f"{name:16} {explain(conn, q)}  ({timed(conn, q, params):.2f} ms)")

        conn.executescript(
            """
            CREATE INDEX idx_orders_tenant_created ON orders(tenant_id, created_at DESC);
            CREATE INDEX idx_orders_email ON orders(email);
            CREATE INDEX idx_orders_open ON orders(tenant_id, created_at DESC) WHERE status='open';
            """
        )
        conn.execute("ANALYZE")
        print("\n== AFTER index ==")
        for name, q, params in queries:
            print(f"{name:16} {explain(conn, q)}  ({timed(conn, q, params):.2f} ms)")
        print("\n== Partial index only when predicate matches ==")
        print("with predicate   ", explain(conn, "SELECT id FROM orders WHERE status='open' AND tenant_id=7 ORDER BY created_at DESC LIMIT 10"))
        print("without predicate", explain(conn, "SELECT id FROM orders WHERE tenant_id=7 ORDER BY created_at DESC LIMIT 10"))
        print("\nNote: SQLite's LIKE prefix optimization depends on COLLATE NOCASE/case_sensitive_like; PG/MySQL rules differ.")
        conn.close()
    finally:
        for suffix in ("", "-wal", "-shm"):
            try:
                os.remove(path + suffix)
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    main()
