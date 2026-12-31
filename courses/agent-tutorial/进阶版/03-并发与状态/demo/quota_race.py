#!/usr/bin/env python3
"""Reproduce a concurrent quota race and fix it with SQLite.

Pure standard library. Run:
    python3 quota_race.py

Scenarios:
  1. unsafe            : SELECT balance -> check -> UPDATE (check-then-act race)
  2. conditional       : UPDATE ... WHERE balance >= 1 (atomic conditional update)
  3. idempotent        : same as conditional + unique request_id (duplicate delivery safe)

The point is not SQLite itself. The same pattern applies to Postgres/Redis:
"read then write" is not atomic; let the storage enforce the invariant.
"""

from __future__ import annotations

import os
import sqlite3
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable


def make_db() -> str:
    fd, path = tempfile.mkstemp(prefix="quota_race_", suffix=".sqlite3")
    os.close(fd)
    reset(path)
    return path


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, timeout=30.0)
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn


def reset(path: str) -> None:
    conn = connect(path)
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS requests;
        CREATE TABLE users (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL);
        CREATE TABLE requests (
            request_id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            amount INTEGER NOT NULL
        );
        INSERT INTO users (id, balance) VALUES (1, 50);
        """
    )
    conn.commit()
    conn.close()


def run_workers(path: str, workers: list[Callable[[str, int], bool]]) -> dict[str, int]:
    barrier = threading.Barrier(len(workers))
    success = 0
    lock = threading.Lock()

    def wrapped(fn: Callable[[str, int], bool], idx: int) -> None:
        nonlocal success
        barrier.wait()
        ok = fn(path, idx)
        if ok:
            with lock:
                success += 1

    with ThreadPoolExecutor(max_workers=len(workers)) as pool:
        list(pool.map(lambda pair: wrapped(*pair), zip(workers, range(len(workers)))))
    conn = connect(path)
    balance = conn.execute("SELECT balance FROM users WHERE id=1").fetchone()[0]
    conn.close()
    return {"success": success, "balance": balance}


def unsafe(path: str, idx: int) -> bool:
    conn = connect(path)
    try:
        balance = conn.execute("SELECT balance FROM users WHERE id=1").fetchone()[0]
        if balance < 1:
            return False
        time.sleep(0.002)  # widen the race window
        conn.execute("UPDATE users SET balance = balance - 1 WHERE id=1")
        conn.commit()
        return True
    finally:
        conn.close()


def conditional(path: str, idx: int) -> bool:
    conn = connect(path)
    try:
        cur = conn.execute(
            "UPDATE users SET balance = balance - 1 WHERE id=1 AND balance >= 1"
        )
        conn.commit()
        return cur.rowcount == 1
    finally:
        conn.close()


def idempotent(path: str, idx: int) -> bool:
    request_id = f"req-{idx % 100}"  # 100 unique requests, each delivered twice (idx 0..199)
    conn = connect(path)
    try:
        cur = conn.execute(
            "INSERT OR IGNORE INTO requests(request_id, user_id, amount) VALUES (?, 1, 1)",
            (request_id,),
        )
        if cur.rowcount == 0:
            return False  # duplicate delivery, already handled
        upd = conn.execute(
            "UPDATE users SET balance = balance - 1 WHERE id=1 AND balance >= 1"
        )
        conn.commit()
        return upd.rowcount == 1
    finally:
        conn.close()


def main() -> None:
    print("余额 50，并发请求各扣 1：")
    print("=" * 60)

    path = make_db()
    try:
        r1 = run_workers(path, [unsafe] * 100)
        print(f"1) unsafe      : 成功 {r1['success']:>3} 次, 最终余额 {r1['balance']:>4}  <- 超扣")

        reset(path)
        r2 = run_workers(path, [conditional] * 100)
        print(f"2) conditional : 成功 {r2['success']:>3} 次, 最终余额 {r2['balance']:>4}  <- 正确")

        reset(path)
        r3 = run_workers(path, [idempotent] * 200)
        print(f"3) idempotent  : 成功 {r3['success']:>3} 次, 最终余额 {r3['balance']:>4}  <- 重复投递不重复扣")
    finally:
        for suffix in ("", "-wal", "-shm"):
            try:
                os.remove(path + suffix)
            except FileNotFoundError:
                pass

    print("=" * 60)
    print("思考：如果换成 Redis 或 Postgres，同样的 check-then-act 会怎样？")
    print("如果余额存在 Redis、订单存在 Postgres，又该如何保证一致？")


if __name__ == "__main__":
    main()
