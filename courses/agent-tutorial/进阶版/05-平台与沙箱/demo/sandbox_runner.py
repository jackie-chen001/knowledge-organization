#!/usr/bin/env python3
"""Run a command inside a hardened Docker container (teaching demo).

Requires Docker. The script uses --pull=never, so it will NOT download images.
If the image is missing locally, docker will fail; pre-pull or build it yourself.

Run:
    python3 sandbox_runner.py --dry-run
    python3 sandbox_runner.py --image python:3.12-slim --timeout 5 \
        --cmd "python -c 'print(1+1)'"

This demonstrates the "Docker baseline" from chapter 05:
cgroup limits, no network, non-root user, read-only rootfs, tmpfs workspace,
cap-drop ALL, no-new-privileges, pids-limit, timeout kill and orphan cleanup.

WARNING: Docker containers share the host kernel. This is NOT a hostile
multi-tenant security boundary. Production untrusted code needs gVisor/Kata/
Firecracker or dedicated nodes.
"""

from __future__ import annotations

import argparse
import shlex
import shutil
import subprocess
import sys
import uuid


def build_command(args: argparse.Namespace, name: str) -> list[str]:
    return [
        "docker", "run", "--rm", "--pull=never",
        "--name", name,
        "--label", f"mini-sandbox.run={name}",
        "--network", "none",
        "--memory", args.memory,
        "--memory-swap", args.memory,
        "--cpus", args.cpus,
        "--pids-limit", str(args.pids),
        "--user", args.user,
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--read-only",
        "--tmpfs", f"/workspace:rw,nosuid,nodev,size={args.tmpfs},uid=65534",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=16m",
        "--workdir", "/workspace",
        "--env", "HOME=/tmp",
        args.image, "sh", "-c", args.cmd,
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a command in a hardened Docker sandbox")
    parser.add_argument("--image", default="python:3.12-slim")
    parser.add_argument("--cmd", default="python -c 'print(\"hello from sandbox\")'")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--memory", default="256m")
    parser.add_argument("--cpus", default="0.5")
    parser.add_argument("--pids", type=int, default=64)
    parser.add_argument("--tmpfs", default="64m")
    parser.add_argument("--user", default="65534:65534")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    name = f"mini-sandbox-{uuid.uuid4().hex[:8]}"
    cmd = build_command(args, name)

    if args.dry_run:
        print(shlex.join(cmd))
        return 0

    if shutil.which("docker") is None:
        print("docker not found in PATH", file=sys.stderr)
        return 127

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    timed_out = False
    try:
        out, _ = proc.communicate(timeout=args.timeout)
        print(out, end="")
        print(f"[exit={proc.returncode} timeout=False]")
    except subprocess.TimeoutExpired:
        timed_out = True
        print(f"[timeout after {args.timeout}s, killing container {name}]")
        subprocess.run(["docker", "kill", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            out, _ = proc.communicate(timeout=5)
            print(out, end="")
        except subprocess.TimeoutExpired:
            proc.kill()
        print("[timeout=True]")
    finally:
        # Belt and suspenders: remove container if it is still around.
        subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 1 if timed_out else proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
