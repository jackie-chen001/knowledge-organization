#!/usr/bin/env python3
"""Minimal trace/span demo (pure standard library).

Shows the core idea behind OpenTelemetry tracing:
  - one trace_id per request;
  - parent/child span relationships;
  - durations and attributes;
  - spans emitted as JSON lines.

It does not replace OpenTelemetry; it makes the data model tangible before you
instrument gateway/orchestrator/sandbox with a real SDK.
"""

from __future__ import annotations

import contextvars
import json
import time
import uuid

_current: contextvars.ContextVar["Span | None"] = contextvars.ContextVar("current_span", default=None)


class Span:
    def __init__(self, name: str, trace_id: str, parent_id: str | None, attrs: dict) -> None:
        self.name = name
        self.trace_id = trace_id
        self.parent_id = parent_id
        self.span_id = uuid.uuid4().hex[:8]
        self.attrs = attrs
        self.start = time.perf_counter()
        self._token: contextvars.Token | None = None

    def __enter__(self) -> "Span":
        self._token = _current.set(self)
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        duration_ms = round((time.perf_counter() - self.start) * 1000, 2)
        if self._token is not None:
            _current.reset(self._token)
        record = {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_id": self.parent_id,
            "name": self.name,
            "duration_ms": duration_ms,
            "attributes": self.attrs,
        }
        if exc_type is not None:
            record["error"] = f"{exc_type.__name__}: {exc}"
        print(json.dumps(record, ensure_ascii=False))
        return False


def span(name: str, **attrs) -> Span:
    parent = _current.get()
    trace_id = parent.trace_id if parent else uuid.uuid4().hex[:16]
    parent_id = parent.span_id if parent else None
    return Span(name, trace_id, parent_id, attrs)


def handle_request(tenant: str, model: str) -> None:
    with span("gateway.request", tenant=tenant, model=model):
        with span("auth.check", tenant=tenant):
            time.sleep(0.001)
        with span("quota.reserve", tokens=65):
            time.sleep(0.001)
        with span("upstream.call", model=model):
            time.sleep(0.004)
            with span("llm.first_token"):
                time.sleep(0.001)
        with span("billing.settle", actual=12):
            time.sleep(0.001)


if __name__ == "__main__":
    print("# trace demo: gateway.request -> auth/quota/upstream(ttft)/billing")
    handle_request("demo", "mock-model")
