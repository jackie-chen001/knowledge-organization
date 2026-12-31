#!/usr/bin/env python3
"""A tiny durable orchestrator demo (pure standard library).

It shows the 9 concepts from the textbook in a minimal form:
  Run / Agent (nodes) / State / Edge (ordered nodes) / Tool /
  Checkpoint / Interrupt (HITL) / Runtime Policy / Idempotency

Run:
    python3 mini_orchestrator.py

Demo 1: normal workflow pauses for approval, then resumes and completes.
Demo 2: simulated crash after a tool side effect but before checkpoint;
        resume re-runs the node, but the idempotent tool does NOT execute twice.
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
import time
import uuid
from typing import Any, Callable


class Orchestrator:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.crash_after_tool = False
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 30000")
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS runs (
                run_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                state TEXT NOT NULL,
                step INTEGER NOT NULL,
                pending TEXT
            );
            CREATE TABLE IF NOT EXISTS idempotency (
                key TEXT PRIMARY KEY,
                result TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS side_effects (
                run_id TEXT NOT NULL,
                name TEXT NOT NULL,
                count INTEGER NOT NULL,
                PRIMARY KEY (run_id, name)
            );
            """
        )
        conn.commit()
        conn.close()

    # ---------- persistence ----------

    def _save(self, run_id: str, status: str, state: dict[str, Any], step: int, pending: dict[str, Any] | None) -> None:
        conn = self._connect()
        conn.execute(
            """
            INSERT INTO runs(run_id, status, state, step, pending)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(run_id) DO UPDATE SET
                status=excluded.status, state=excluded.state,
                step=excluded.step, pending=excluded.pending
            """,
            (run_id, status, json.dumps(state, ensure_ascii=False), step,
             json.dumps(pending, ensure_ascii=False) if pending else None),
        )
        conn.commit()
        conn.close()

    def _load(self, run_id: str) -> dict[str, Any]:
        conn = self._connect()
        row = conn.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
        conn.close()
        if row is None:
            raise KeyError(f"unknown run {run_id}")
        return {
            "run_id": row["run_id"],
            "status": row["status"],
            "state": json.loads(row["state"]),
            "step": row["step"],
            "pending": json.loads(row["pending"]) if row["pending"] else None,
        }

    # ---------- idempotent tool ----------

    def call_tool(self, run_id: str, step: int, name: str, args: dict[str, Any]) -> str:
        key = f"{run_id}:{step}:{name}:{json.dumps(args, sort_keys=True, ensure_ascii=False)}"
        result = f"[{name}] result for {args.get('query', '')}"
        conn = self._connect()
        try:
            cur = conn.execute(
                "INSERT OR IGNORE INTO idempotency(key, result) VALUES (?, ?)", (key, result)
            )
            if cur.rowcount == 1:
                # First execution: perform the side effect and record it.
                conn.execute(
                    """
                    INSERT INTO side_effects(run_id, name, count) VALUES (?, ?, 1)
                    ON CONFLICT(run_id, name) DO UPDATE SET count = count + 1
                    """,
                    (run_id, name),
                )
                print(f"    [tool] {name} executed (side effect #1)")
            else:
                print(f"    [tool] {name} duplicate call -> idempotency cache hit (no side effect)")
            row = conn.execute("SELECT result FROM idempotency WHERE key=?", (key,)).fetchone()
            conn.commit()
            return str(row["result"])
        finally:
            conn.close()

    def side_effect_count(self, run_id: str, name: str) -> int:
        conn = self._connect()
        row = conn.execute(
            "SELECT count FROM side_effects WHERE run_id=? AND name=?", (run_id, name)
        ).fetchone()
        conn.close()
        return int(row["count"]) if row else 0

    # ---------- nodes ----------

    def plan(self, run: dict[str, Any], state: dict[str, Any]) -> None:
        print("[node] plan")
        state["tasks"] = ["检索资料", "人工审批", "汇总输出"]

    def research(self, run: dict[str, Any], state: dict[str, Any], crash_now: bool = False) -> None:
        print("[node] research")
        result = self.call_tool(run["run_id"], run["step"], "search", {"query": state["goal"]})
        state["note"] = result
        if crash_now:
            raise RuntimeError("simulated crash after tool side effect, before checkpoint")

    def approve(self, run: dict[str, Any], state: dict[str, Any]) -> str | None:
        print("[node] approve")
        if not state.get("approved"):
            return "pause"
        print("[node] approve: approved, continue")
        return None

    def finalize(self, run: dict[str, Any], state: dict[str, Any]) -> None:
        print("[node] finalize")
        state["final"] = f"已完成：{state['goal']} | {state['note']}"

    # ---------- engine ----------

    @property
    def nodes(self) -> list[Callable[..., Any]]:
        return [self.plan, self.research, self.approve, self.finalize]

    def _advance(self, run_id: str) -> dict[str, Any]:
        run = self._load(run_id)
        state = run["state"]
        while run["step"] < len(self.nodes):
            node = self.nodes[run["step"]]
            crash_now = self.crash_after_tool and node.__name__ == "research"
            if crash_now:
                self.crash_after_tool = False
            try:
                if node.__name__ == "research":
                    outcome = node(run, state, crash_now=crash_now)
                else:
                    outcome = node(run, state)
            except Exception:
                # Crash: do not advance the step. The checkpoint from the previous step stays.
                self._save(run_id, "running", state, run["step"], None)
                raise
            if outcome == "pause":
                pending = {"kind": "approval", "question": f"是否批准发布：{state['goal']}？"}
                self._save(run_id, "paused", state, run["step"], pending)
                run["status"] = "paused"
                run["pending"] = pending
                return run
            run["step"] += 1
            self._save(run_id, "running", state, run["step"], None)
        self._save(run_id, "succeeded", state, run["step"], None)
        run["status"] = "succeeded"
        run["pending"] = None
        return run

    def start(self, goal: str, crash_after_tool: bool = False, run_id: str | None = None) -> str:
        run_id = run_id or "run-" + uuid.uuid4().hex[:8]
        state = {"goal": goal, "tasks": [], "note": None, "approved": False, "final": None}
        self._save(run_id, "running", state, 0, None)
        self.crash_after_tool = crash_after_tool
        self._advance(run_id)
        return run_id

    def resume(self, run_id: str, approved: bool = False) -> dict[str, Any]:
        run = self._load(run_id)
        if run["status"] not in ("paused", "running"):
            return run
        if approved and run["status"] == "paused":
            run["state"]["approved"] = True
        self._save(run_id, "running", run["state"], run["step"], None)
        return self._advance(run_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="Mini durable orchestrator demo")
    parser.add_argument("--db", default="", help="SQLite path (default: temp file)")
    args = parser.parse_args()

    db_path = args.db
    cleanup = False
    if not db_path:
        fd, db_path = tempfile.mkstemp(prefix="mini_orchestrator_", suffix=".sqlite3")
        os.close(fd)
        cleanup = True

    try:
        engine = Orchestrator(db_path)

        print("=" * 64)
        print("Demo 1: 正常流程 + 人工审批暂停/恢复")
        print("=" * 64)
        run1 = engine.start("调研 LLM 网关方案")
        r = engine._load(run1)
        print(f"status={r['status']} step={r['step']} pending={r['pending']}")
        r = engine.resume(run1, approved=True)
        print(f"status={r['status']} final={r['state']['final']}")

        print()
        print("=" * 64)
        print("Demo 2: 工具已执行但 checkpoint 前崩溃，恢复后不重复执行")
        print("=" * 64)
        run2 = "run-crash-demo"
        try:
            engine.start("调研多智能体", crash_after_tool=True, run_id=run2)
        except RuntimeError as exc:
            print(f"!! crashed: {exc}")
        print(f"status after crash: {engine._load(run2)['status']}, side_effects(search)={engine.side_effect_count(run2, 'search')}")
        r = engine.resume(run2)  # re-runs research; idempotency prevents duplicate side effect
        print(f"status after crash-resume: {r['status']} pending={r['pending']}")
        r = engine.resume(run2, approved=True)
        print(f"final status: {r['status']} side_effects(search)={engine.side_effect_count(run2, 'search')}")
        print(f"final state: {r['state']['final']}")
    finally:
        if cleanup:
            for suffix in ("", "-wal", "-shm"):
                try:
                    os.remove(db_path + suffix)
                except FileNotFoundError:
                    pass


if __name__ == "__main__":
    main()
