#!/usr/bin/env python3
"""Back-of-envelope capacity estimate (standard library).

Run:
    python3 capacity_calc.py
    python3 capacity_calc.py --dau 1000000 --requests-per-user 20 --peak-factor 5
"""

from __future__ import annotations

import argparse
import math


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dau", type=float, default=1_000_000)
    p.add_argument("--requests-per-user", type=float, default=20)
    p.add_argument("--peak-factor", type=float, default=5)
    p.add_argument("--response-ms", type=float, default=200)
    p.add_argument("--response-kb", type=float, default=10)
    p.add_argument("--record-kb", type=float, default=1)
    p.add_argument("--daily-records", type=float, default=20_000_000)
    p.add_argument("--replicas", type=int, default=3)
    p.add_argument("--retention-days", type=int, default=30)
    p.add_argument("--cost-per-million-usd", type=float, default=2.0)
    args = p.parse_args()

    avg_qps = args.dau * args.requests_per_user / 86400
    peak_qps = avg_qps * args.peak_factor
    in_flight = peak_qps * (args.response_ms / 1000.0)
    bandwidth_mbps = peak_qps * args.response_kb / 1024.0  # MB/s (decimal-ish)
    daily_gb = args.daily_records * args.record_kb / (1024 * 1024)  # GB/day
    storage_tb = daily_gb * args.retention_days * args.replicas / 1024
    monthly_requests = args.dau * args.requests_per_user * 30
    monthly_cost = monthly_requests / 1_000_000 * args.cost_per_million_usd

    print("Capacity estimate (assumptions are yours to challenge)")
    print(f"  DAU: {args.dau:,.0f}, requests/user/day: {args.requests_per_user:g}, peak factor: {args.peak_factor:g}")
    print(f"  avg QPS        = {avg_qps:,.1f}")
    print(f"  peak QPS       = {peak_qps:,.1f}")
    print(f"  in-flight req  = {in_flight:,.1f}  (Little's Law: L = lambda * W)")
    print(f"  peak bandwidth = {bandwidth_mbps:,.1f} KB/s (~{bandwidth_mbps / 1024:,.2f} MB/s)")
    print(f"  daily storage  = {daily_gb:,.2f} GB/day")
    print(f"  retained x{args.retention_days}d x{args.replicas} copies = {storage_tb:,.2f} TB")
    print(f"  monthly reqs   = {monthly_requests:,.0f}")
    print(f"  monthly base cost (at ${args.cost_per_million_usd}/1M) = ${monthly_cost:,.2f}")
    print("\nSensitivity: double DAU ->", f"{peak_qps * 2:,.1f} peak QPS;",
          "double latency ->", f"{in_flight * 2:,.1f} in-flight;",
          "10x retention ->", f"{storage_tb * 10:,.2f} TB")
    print("Next: decide what is strongly consistent vs eventually consistent, and what degrades first.")


if __name__ == "__main__":
    main()
