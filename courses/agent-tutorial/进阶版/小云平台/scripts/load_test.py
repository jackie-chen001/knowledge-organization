#!/usr/bin/env python3
"""Open-loop (fixed arrival rate) load smoke test for the zero-dependency platform.

Uses only the standard library. Start `platform.py` first, then:

    python3 scripts/load_test.py \
      --url http://127.0.0.1:9210/v1/chat/completions \
      --rate 50 --duration 5 --tenant loadtest

Note: it measures client-observed latency including TCP handshake and local
loopback overhead. Use k6 from 01-架构基础/demo for the full open-loop baseline.
"""

from __future__ import annotations

import argparse
import http.client
import json
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit


def percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        return 0.0
    k = (len(sorted_values) - 1) * (p / 100.0)
    lo = int(k)
    hi = min(lo + 1, len(sorted_values) - 1)
    if lo == hi:
        return sorted_values[lo]
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (k - lo)


def one_request(host: str, port: int, path: str, tenant: str, req_id: str, timeout: float) -> tuple[int, float]:
    start = time.perf_counter()
    status = 0
    conn = http.client.HTTPConnection(host, port, timeout=timeout)
    try:
        payload = json.dumps({
            "model": "mock-model",
            "messages": [{"role": "user", "content": "hello from load_test"}],
        }).encode("utf-8")
        conn.request("POST", path, body=payload, headers={
            "Content-Type": "application/json",
            "X-Tenant": tenant,
            "X-Request-Id": req_id,
        })
        resp = conn.getresponse()
        resp.read()
        status = resp.status
    except Exception:
        status = 0
    finally:
        conn.close()
    latency_ms = (time.perf_counter() - start) * 1000.0
    return status, latency_ms


def main() -> None:
    parser = argparse.ArgumentParser(description="Local open-loop load smoke test")
    parser.add_argument("--url", default="http://127.0.0.1:9210/v1/chat/completions")
    parser.add_argument("--rate", type=float, default=50.0)
    parser.add_argument("--duration", type=float, default=5.0)
    parser.add_argument("--tenant", default="loadtest")
    parser.add_argument("--max-workers", type=int, default=100)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    url = urlsplit(args.url)
    host = url.hostname or "127.0.0.1"
    port = url.port or 80
    path = url.path or "/v1/chat/completions"
    total = max(1, int(args.rate * args.duration))

    results: list[tuple[int, float]] = []
    pool = ThreadPoolExecutor(max_workers=args.max_workers)
    futures = []
    wall_start = time.perf_counter()
    try:
        for i in range(total):
            due = wall_start + i / args.rate
            delay = due - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
            futures.append(pool.submit(
                one_request, host, port, path, args.tenant,
                f"load-{int(time.time() * 1000)}-{i}", args.timeout,
            ))
        results = [f.result() for f in futures]
    finally:
        pool.shutdown(wait=True)
    wall = time.perf_counter() - wall_start

    latencies = sorted(lat for _, lat in results)
    statuses: dict[str, int] = {}
    for status, _ in results:
        statuses[str(status)] = statuses.get(str(status), 0) + 1
    summary = {
        "url": args.url,
        "rate_per_sec": args.rate,
        "duration_sec": args.duration,
        "requests": total,
        "wall_sec": round(wall, 3),
        "status_counts": statuses,
        "latency_ms": {
            "avg": round(statistics.mean(latencies), 2) if latencies else 0,
            "p50": round(percentile(latencies, 50), 2),
            "p95": round(percentile(latencies, 95), 2),
            "p99": round(percentile(latencies, 99), 2),
            "max": round(latencies[-1], 2) if latencies else 0,
        },
    }
    text = json.dumps(summary, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"saved to {args.out}")


if __name__ == "__main__":
    main()
