#!/usr/bin/env python3
"""小云平台零依赖演示：一次启动 mock 上游 + 网关 + 编排服务。

Run:
    cd 进阶版/小云平台
    python3 platform.py

Services:
    mock upstream   http://127.0.0.1:9100
    gateway         http://127.0.0.1:9200
    orchestrator    http://127.0.0.1:9300

This is a teaching skeleton. Production would replace SQLite with Postgres,
in-process rate limiting with Redis Lua, and the fake orchestrator with a real
durable engine (see modules 02-05).
"""

from __future__ import annotations

import argparse
import os
import signal
import threading
import time
from typing import Any

from lib.ledger import Ledger
from services.gateway import make_server as make_gateway
from services.mock_upstream import make_server as make_mock
from services.orchestrator import make_server as make_orchestrator
from services.sandbox_api import make_server as make_sandbox


def start_in_thread(server: Any, name: str) -> threading.Thread:
    thread = threading.Thread(target=server.serve_forever, name=name, daemon=True)
    thread.start()
    return thread


def main() -> None:
    parser = argparse.ArgumentParser(description="小云平台 zero-dependency demo")
    parser.add_argument("--db", default="xiaoyun.db")
    parser.add_argument("--mock-port", type=int, default=9100)
    parser.add_argument("--gateway-port", type=int, default=9200)
    parser.add_argument("--orchestrator-port", type=int, default=9300)
    parser.add_argument("--sandbox-port", type=int, default=9400)
    parser.add_argument("--allow-docker", action="store_true",
                        help="allow real docker execution in sandbox API (default: dry-run only)")
    parser.add_argument("--rpm", type=int, default=60)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--upstream", default="", help="use an external upstream instead of starting mock")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    db_path = os.path.abspath(args.db)
    ledger = Ledger(db_path)
    for tenant in ("demo", "tenant-a", "tenant-b"):
        ledger.ensure_account(tenant, 100000)

    servers: list[Any] = []
    stop = threading.Event()

    def handle_stop(signum: int, frame: Any) -> None:
        stop.set()

    signal.signal(signal.SIGINT, handle_stop)
    signal.signal(signal.SIGTERM, handle_stop)

    upstream = args.upstream
    if not upstream:
        mock = make_mock(
            port=args.mock_port,
            chunk_delay_ms=5,
            verbose=args.verbose,
        )
        servers.append(mock)
        start_in_thread(mock, "mock-upstream")
        upstream = f"http://127.0.0.1:{args.mock_port}"

    gateway = make_gateway(
        port=args.gateway_port,
        upstream=upstream,
        db_path=db_path,
        rpm=args.rpm,
        retries=args.retries,
        ledger=ledger,
        verbose=args.verbose,
    )
    orchestrator = make_orchestrator(
        port=args.orchestrator_port,
        db_path=db_path,
        verbose=args.verbose,
    )
    sandbox = make_sandbox(
        port=args.sandbox_port,
        db_path=db_path,
        allow_docker=args.allow_docker,
        verbose=args.verbose,
    )
    servers.extend([gateway, orchestrator, sandbox])
    start_in_thread(gateway, "gateway")
    start_in_thread(orchestrator, "orchestrator")
    start_in_thread(sandbox, "sandbox")

    print("小云平台 demo 已启动：")
    print(f"  mock upstream : http://127.0.0.1:{args.mock_port}")
    print(f"  gateway       : http://127.0.0.1:{args.gateway_port}")
    print(f"  orchestrator  : http://127.0.0.1:{args.orchestrator_port}")
    print(f"  sandbox       : http://127.0.0.1:{args.sandbox_port} (allow_docker={args.allow_docker})")
    print(f"  sqlite        : {db_path}")
    print("按 Ctrl+C 停止。")

    try:
        while not stop.wait(0.5):
            pass
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()
        print("\n已停止。")


if __name__ == "__main__":
    main()
