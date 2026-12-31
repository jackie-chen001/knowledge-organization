"""In-process token bucket rate limiter (per tenant).

This mirrors the Lua script in 进阶版/03-并发与状态/demo/redis_rate_limit.lua.
In production, replace the per-process dict with a shared Redis Lua script so
all gateway replicas share the same counters.
"""

from __future__ import annotations

import math
import threading
import time
from typing import Callable


class TokenBucket:
    def __init__(self, rpm: int, burst: int | None = None, clock: Callable[[], float] | None = None) -> None:
        self.rpm = max(0, rpm)
        self.rate = self.rpm / 60.0
        self.capacity = float(burst if burst is not None else max(1, rpm))
        self.tokens = self.capacity
        self.clock = clock or time.monotonic
        self.last = self.clock()
        self._lock = threading.Lock()

    def allow(self, cost: float = 1.0) -> tuple[bool, float]:
        if self.rpm <= 0:
            return True, 0.0
        with self._lock:
            now = self.clock()
            elapsed = max(0.0, now - self.last)
            self.last = now
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
            if self.tokens >= cost:
                self.tokens -= cost
                return True, 0.0
            retry_after = (cost - self.tokens) / self.rate if self.rate > 0 else 1.0
            return False, max(1.0, math.ceil(retry_after))


class TenantRateLimiter:
    def __init__(self, rpm: int, burst: int | None = None) -> None:
        self.rpm = rpm
        self.burst = burst
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def allow(self, tenant: str, cost: float = 1.0) -> tuple[bool, float]:
        with self._lock:
            bucket = self._buckets.get(tenant)
            if bucket is None:
                bucket = TokenBucket(self.rpm, self.burst)
                self._buckets[tenant] = bucket
        return bucket.allow(cost)
