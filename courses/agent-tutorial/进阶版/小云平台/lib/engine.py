"""Durable mini run engine with checkpoints, HITL approval and idempotent tools.

This is the V3 slice of 小云平台:
  - a run is a small state machine: plan -> research(tool) -> approve(HITL) -> finalize;
  - every step writes a checkpoint;
  - tool calls are idempotent by idempotency_key;
  - budget is checked before each step;
  - run updates use optimistic locking (version) to reject concurrent stale writes.

It is intentionally tiny. Compare the concepts with LangGraph checkpoints,
OpenAI Agents SDK RunState, Microsoft Agent Framework workflows and Temporal.
"""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
from typing import Any

from lib.streams import EventStore


class RunConflict(Exception):
    pass


class RunEngine:
    def __init__(self, db_path: str, events: EventStore | None = None) -> None:
        self.db_path = db_path
        self.events = events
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
                CREATE TABLE IF NOT EXISTS agent_runs (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    goal TEXT NOT NULL,
                    status TEXT NOT NULL,
                    step INTEGER NOT NULL DEFAULT 0,
                    state TEXT NOT NULL,
                    pending TEXT,
                    budget_tokens INTEGER NOT NULL DEFAULT 500,
                    spent_tokens INTEGER NOT NULL DEFAULT 0,
                    version INTEGER NOT NULL DEFAULT 1,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS agent_checkpoints (
                    run_id TEXT NOT NULL,
                    step INTEGER NOT NULL,
                    state TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    PRIMARY KEY (run_id, step)
                );
                CREATE TABLE IF NOT EXISTS tool_executions (
                    idempotency_key TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    step INTEGER NOT NULL,
                    tool_name TEXT NOT NULL,
                    result TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                """
            )
        finally:
            conn.close()

    # ---------- persistence ----------

    def _load(self, run_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM agent_runs WHERE id = ?", (run_id,)).fetchone()
            if row is None:
                return None
            run = dict(row)
            run["state"] = json.loads(run["state"])
            run["pending"] = json.loads(run["pending"]) if run["pending"] else None
            return run
        finally:
            conn.close()

    def _update(self, run_id: str, expected_version: int, **fields: Any) -> int:
        version = expected_version + 1
        fields["version"] = version
        fields["updated_at"] = time.time()
        cols = ", ".join(f"{k} = ?" for k in fields)
        values = [json.dumps(v, ensure_ascii=False) if k in ("state", "pending") and v is not None else v
                  for k, v in fields.items()]
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            cur = conn.execute(
                f"UPDATE agent_runs SET {cols} WHERE id = ? AND version = ?",
                (*values, run_id, expected_version),
            )
            if cur.rowcount != 1:
                conn.execute("ROLLBACK")
                raise RunConflict(f"run {run_id} changed concurrently")
            conn.execute("COMMIT")
            return version
        except Exception:
            try:
                conn.execute("ROLLBACK")
            except Exception:
                pass
            raise
        finally:
            conn.close()

    def _save_checkpoint(self, run_id: str, step: int, state: dict[str, Any]) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO agent_checkpoints(run_id, step, state, created_at) "
                "VALUES (?, ?, ?, ?)",
                (run_id, step, json.dumps(state, ensure_ascii=False), time.time()),
            )
        finally:
            conn.close()

    def checkpoints(self, run_id: str) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT step, state, created_at FROM agent_checkpoints WHERE run_id = ? ORDER BY step",
                (run_id,),
            ).fetchall()
            return [{"step": r["step"], "state": json.loads(r["state"]), "created_at": r["created_at"]}
                    for r in rows]
        finally:
            conn.close()

    # ---------- idempotent tool ----------

    def _call_tool(self, run_id: str, step: int, name: str, args: dict[str, Any]) -> dict[str, Any]:
        key = f"{run_id}:{step}:{name}:{json.dumps(args, sort_keys=True, ensure_ascii=False)}"
        result = {"ok": True, "tool": name, "query": args.get("query", ""),
                  "summary": f"[{name}] 已检索：{args.get('query', '')}"}
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT result FROM tool_executions WHERE idempotency_key = ?", (key,)
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO tool_executions(idempotency_key, run_id, step, tool_name, result, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (key, run_id, step, name, json.dumps(result, ensure_ascii=False), time.time()),
                )
                conn.execute("COMMIT")
                return result
            conn.execute("COMMIT")
            return json.loads(row["result"])
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def tool_execution_count(self, run_id: str) -> int:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM tool_executions WHERE run_id = ?", (run_id,)
            ).fetchone()
            return int(row["n"])
        finally:
            conn.close()

    # ---------- nodes ----------

    NODE_COSTS = {"plan": 10, "research": 40, "approve": 0, "finalize": 20}
    NODE_ORDER = ["plan", "research", "approve", "finalize"]

    def _emit(self, run_id: str, event_type: str, data: dict[str, Any]) -> None:
        if self.events is not None:
            self.events.append(run_id, event_type, data)

    def _advance(self, run_id: str) -> dict[str, Any]:
        run = self._load(run_id)
        if run is None:
            raise KeyError(run_id)
        state = run["state"]
        version = int(run["version"])
        status = run["status"]
        step = int(run["step"])
        spent = int(run["spent_tokens"])

        while step < len(self.NODE_ORDER):
            node = self.NODE_ORDER[step]
            cost = self.NODE_COSTS[node]
            if spent + cost > int(run["budget_tokens"]):
                version = self._update(
                    run_id, version, status="failed", pending=None,
                    state=state, step=step, spent_tokens=spent,
                )
                self._emit(run_id, "agent.failed", {"reason": "budget_exceeded", "step": step})
                break

            if node == "plan":
                state["tasks"] = ["检索资料", "人工审批", "汇总输出"]
            elif node == "research":
                tool = self._call_tool(run_id, step, "search", {"query": state["goal"]})
                state["note"] = tool["summary"]
                state["tool_calls"] = int(state.get("tool_calls", 0)) + 1
            elif node == "approve":
                if not state.get("approved"):
                    pending = {"kind": "approval", "question": f"是否批准发布：{state['goal']}？"}
                    version = self._update(
                        run_id, version, status="paused", pending=pending,
                        state=state, step=step, spent_tokens=spent,
                    )
                    self._emit(run_id, "agent.paused", {"step": step, "pending": pending})
                    status = "paused"
                    break
            elif node == "finalize":
                state["final"] = f"已完成：{state['goal']} | {state.get('note', '')}"

            spent += cost
            step += 1
            version = self._update(
                run_id, version, status="running", pending=None,
                state=state, step=step, spent_tokens=spent,
            )
            self._save_checkpoint(run_id, step, state)
            self._emit(run_id, "agent.step", {"step": step, "node": node, "spent_tokens": spent})

        if status != "paused" and step >= len(self.NODE_ORDER):
            version = self._update(
                run_id, version, status="succeeded", pending=None,
                state=state, step=step, spent_tokens=spent,
            )
            self._emit(run_id, "agent.completed", {"final": state.get("final")})
        result = self._load(run_id)
        assert result is not None
        return result

    # ---------- public API ----------

    def create_run(self, tenant_id: str, session_id: str, goal: str,
                   budget_tokens: int = 500) -> dict[str, Any]:
        run_id = "run-" + uuid.uuid4().hex[:12]
        state = {"goal": goal, "tasks": [], "note": None, "approved": False,
                 "final": None, "tool_calls": 0}
        now = time.time()
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO agent_runs(id, tenant_id, session_id, goal, status, step, state, "
                "budget_tokens, spent_tokens, version, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, 'running', 0, ?, ?, 0, 1, ?, ?)",
                (run_id, tenant_id, session_id, goal, json.dumps(state, ensure_ascii=False),
                 budget_tokens, now, now),
            )
        finally:
            conn.close()
        self._emit(run_id, "agent.started", {"goal": goal, "budget_tokens": budget_tokens})
        return self._advance(run_id)

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        return self._load(run_id)

    def approve(self, run_id: str, approved: bool = True) -> dict[str, Any]:
        run = self._load(run_id)
        if run is None:
            raise KeyError(run_id)
        if run["status"] != "paused":
            return run
        state = run["state"]
        version = int(run["version"])
        if not approved:
            version = self._update(
                run_id, version, status="failed", pending=None,
                state={**state, "error": "rejected"}, step=run["step"],
                spent_tokens=run["spent_tokens"],
            )
            self._emit(run_id, "agent.rejected", {"step": run["step"]})
            result = self._load(run_id)
            assert result is not None
            return result
        state["approved"] = True
        version = self._update(
            run_id, version, status="running", pending=None,
            state=state, step=run["step"], spent_tokens=run["spent_tokens"],
        )
        return self._advance(run_id)

    def cancel(self, run_id: str) -> dict[str, Any]:
        run = self._load(run_id)
        if run is None:
            raise KeyError(run_id)
        if run["status"] in ("succeeded", "failed", "cancelled"):
            return run
        version = self._update(
            run_id, int(run["version"]), status="cancelled", pending=None,
            state=run["state"], step=run["step"], spent_tokens=run["spent_tokens"],
        )
        self._emit(run_id, "agent.cancelled", {"step": run["step"]})
        result = self._load(run_id)
        assert result is not None
        return result
