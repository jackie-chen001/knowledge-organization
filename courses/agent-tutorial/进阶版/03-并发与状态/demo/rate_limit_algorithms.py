#!/usr/bin/env python3
"""Compare fixed window, token bucket and GCRA on a small virtual timeline.

Pure standard library. Run:
    python3 rate_limit_algorithms.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Protocol


class Limiter(Protocol):
    def allow(self, now: float) -> bool: ...


@dataclass
class FixedWindow:
    limit: int = 5
    window: float = 10.0
    start: float = -1.0
    count: int = 0

    def allow(self, now: float) -> bool:
        if self.start < 0 or now >= self.start + self.window:
            self.start = math.floor(now / self.window) * self.window
            self.count = 0
        if self.count >= self.limit:
            return False
        self.count += 1
        return True


@dataclass
class TokenBucket:
    rate: float = 0.5  # tokens per second
    capacity: int = 5
    tokens: float = 5.0
    last: float = 0.0

    def allow(self, now: float) -> bool:
        elapsed = max(0.0, now - self.last)
        self.last = now
        self.tokens = min(float(self.capacity), self.tokens + elapsed * self.rate)
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


@dataclass
class GCRA:
    """Generic Cell Rate Algorithm: one theoretical arrival time (TAT)."""

    rate: float = 0.5  # requests per second
    burst: int = 5
    tat: float = 0.0

    @property
    def interval(self) -> float:
        return 1.0 / self.rate

    def allow(self, now: float) -> bool:
        # Allow if now is not earlier than TAT - burst * interval.
        if now < self.tat - self.burst * self.interval:
            return False
        if now > self.tat:
            self.tat = now
        self.tat += self.interval
        return True


def main() -> None:
    # Bursts at window boundaries and steady traffic.
    timeline: list[tuple[float, int]] = [
        (0.0, 5),
        (4.9, 5),
        (9.9, 5),
        (10.0, 5),
        (10.1, 5),
        (12.0, 5),
        (15.0, 5),
        (20.0, 5),
    ]
    limiters: dict[str, Limiter] = {
        "fixed window (5 / 10s)": FixedWindow(limit=5, window=10.0),
        "token bucket (0.5/s, cap 5)": TokenBucket(rate=0.5, capacity=5),
        "GCRA (0.5/s, burst 5)": GCRA(rate=0.5, burst=5),
    }
    print(f"{'time':>6} | " + " | ".join(f"{name:>28}" for name in limiters))
    print("-" * 110)
    totals = {name: 0 for name in limiters}
    for t, n in timeline:
        row = []
        for name, limiter in limiters.items():
            accepted = sum(1 for _ in range(n) if limiter.allow(t))
            totals[name] += accepted
            row.append(f"{accepted}/{n} accepted".rjust(28))
        print(f"{t:>6.1f} | " + " | ".join(row))
    print("-" * 110)
    for name, total in totals.items():
        print(f"{name:>32}: total accepted = {total}")
    print("\n观察：固定窗口在 9.9s 和 10.0s 跨窗口边界时几乎放行了两倍突发；")
    print("令牌桶/GCRA 用持续速率 + 突发容量把流量摊平，代价是合法突发会被拒。")


if __name__ == "__main__":
    main()
