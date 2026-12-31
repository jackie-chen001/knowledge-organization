"""Docker sandbox service (V4 slice).

Default mode is dry-run: it builds the hardened `docker run` command and records
the request, without executing Docker. Set allow_docker=True (or platform.py
--allow-docker) to actually run a pre-existing local image. The script uses
--pull=never so it will never download images.

WARNING: Docker shares the host kernel. This is a resource/escape baseline for
teaching, not a hard multi-tenant security boundary.
"""

from __future__ import annotations

import shlex
import shutil
import sqlite3
import subprocess
import time
import uuid
from typing import Any


def build_docker_command(image: str, cmd: str, name: str, memory: str = "256m",
                         cpus: str = "0.5", pids: int = 64, tmpfs: str = "64m") -> list[str]:
    return [
        "docker", "run", "--rm", "--pull=never",
        "--name", name,
        "--label", f"mini-sandbox.run={name}",
        "--network", "none",
        "--memory", memory,
        "--memory-swap", memory,
        "--cpus", cpus,
        "--pids-limit", str(pids),
        "--user", "65534:65534",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--read-only",
        "--tmpfs", f"/workspace:rw,nosuid,nodev,size={tmpfs},uid=65534",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=16m",
        "--workdir", "/workspace",
        "--env", "HOME=/tmp",
        image, "sh", "-c", cmd,
    ]


class SandboxService:
    def __init__(self, db_path: str, allow_docker: bool = False) -> None:
        self.db_path = db_path
        self.allow_docker = allow_docker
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
                CREATE TABLE IF NOT EXISTS sandbox_runs (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    image TEXT NOT NULL,
                    cmd TEXT NOT NULL,
                    status TEXT NOT NULL,
                    exit_code INTEGER,
                    output TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                """
            )
        finally:
            conn.close()

    def _save(self, run: dict[str, Any]) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO sandbox_runs"
                "(id, tenant_id, image, cmd, status, exit_code, output, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (run["id"], run["tenant_id"], run["image"], run["cmd"], run["status"],
                 run.get("exit_code"), run.get("output", ""), run["created_at"]),
            )
        finally:
            conn.close()

    def create_run(self, tenant_id: str, cmd: str, image: str = "python:3.12-slim",
                   timeout: float = 5.0, dry_run: bool = True) -> dict[str, Any]:
        run_id = "sbx-" + uuid.uuid4().hex[:12]
        name = f"mini-sandbox-{uuid.uuid4().hex[:8]}"
        command = build_docker_command(image, cmd, name)
        now = time.time()
        run: dict[str, Any] = {
            "id": run_id,
            "tenant_id": tenant_id,
            "image": image,
            "cmd": cmd,
            "command": command,
            "status": "dry_run",
            "exit_code": None,
            "output": shlex.join(command),
            "created_at": now,
        }
        if not dry_run:
            if not self.allow_docker:
                run["status"] = "rejected"
                run["output"] = "docker execution disabled; run platform with --allow-docker"
                self._save(run)
                return run
            if shutil.which("docker") is None:
                run["status"] = "failed"
                run["exit_code"] = 127
                run["output"] = "docker not found in PATH"
                self._save(run)
                return run
            proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                out, _ = proc.communicate(timeout=timeout)
                run["status"] = "succeeded" if proc.returncode == 0 else "failed"
                run["exit_code"] = proc.returncode
                run["output"] = (out or "")[:20000]
            except subprocess.TimeoutExpired:
                run["status"] = "timeout"
                subprocess.run(["docker", "kill", name], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
                try:
                    out, _ = proc.communicate(timeout=5)
                    run["output"] = (out or "")[:20000]
                except subprocess.TimeoutExpired:
                    proc.kill()
                run["exit_code"] = None
            finally:
                subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
        self._save(run)
        return run

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM sandbox_runs WHERE id = ?", (run_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def list_runs(self, tenant_id: str) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM sandbox_runs WHERE tenant_id = ? ORDER BY created_at DESC",
                (tenant_id,),
            ).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
