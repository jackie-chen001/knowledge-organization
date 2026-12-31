from __future__ import annotations

import http.client
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from lib.engine import RunEngine
from lib.ledger import Ledger
from lib.queue import JobQueue
from lib.rate_limit import TokenBucket
from lib.sandbox import SandboxService
from lib.store import SessionStore
from lib.streams import EventStore
from services import gateway, mock_upstream, orchestrator, sandbox_api


def temp_db() -> str:
    fd, path = tempfile.mkstemp(prefix="xiaoyun_test_", suffix=".sqlite3")
    os.close(fd)
    return path


def cleanup_db(path: str) -> None:
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(path + suffix)
        except FileNotFoundError:
            pass


class LedgerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.ledger = Ledger(self.path)
        self.ledger.ensure_account("t", 50)

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_reserve_settle_release_idempotent(self) -> None:
        self.assertTrue(self.ledger.reserve("t", "r1", 10)["ok"])
        self.assertEqual(self.ledger.balance("t"), 40)
        self.assertTrue(self.ledger.settle("t", "r1", 4)["ok"])
        self.assertEqual(self.ledger.balance("t"), 46)
        dup = self.ledger.settle("t", "r1", 4)
        self.assertTrue(dup.get("duplicate"))
        self.assertEqual(self.ledger.balance("t"), 46)

        self.assertTrue(self.ledger.reserve("t", "r2", 10)["ok"])
        self.assertEqual(self.ledger.balance("t"), 36)
        self.assertTrue(self.ledger.release("t", "r2")["ok"])
        self.assertEqual(self.ledger.balance("t"), 46)

        fail = self.ledger.reserve("t", "r3", 100)
        self.assertFalse(fail["ok"])
        self.assertEqual(fail["reason"], "insufficient_quota")
        self.assertEqual(self.ledger.balance("t"), 46)

    def test_concurrent_reserve_no_overdraw(self) -> None:
        def worker(i: int) -> bool:
            return bool(self.ledger.reserve("t", f"req-{i}", 1)["ok"])

        with ThreadPoolExecutor(max_workers=32) as pool:
            results = list(pool.map(worker, range(100)))
        self.assertEqual(sum(1 for r in results if r), 50)
        self.assertEqual(self.ledger.balance("t"), 0)


class RateLimitTests(unittest.TestCase):
    def test_token_bucket_burst_and_refill(self) -> None:
        now = [0.0]
        bucket = TokenBucket(rpm=60, burst=2, clock=lambda: now[0])
        self.assertTrue(bucket.allow()[0])
        self.assertTrue(bucket.allow()[0])
        self.assertFalse(bucket.allow()[0])
        now[0] = 1.0
        self.assertTrue(bucket.allow()[0])
        self.assertFalse(bucket.allow()[0])


class StoreLeaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.store = SessionStore(self.path)
        self.session = self.store.create_session("t", "demo")

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_lease_and_fencing(self) -> None:
        lease_a = self.store.acquire_lease(self.session, "worker-a", ttl=0.05)
        self.assertIsNotNone(lease_a)
        assert lease_a is not None
        self.assertIsNone(self.store.acquire_lease(self.session, "worker-b", ttl=0.05))
        time.sleep(0.06)
        lease_b = self.store.acquire_lease(self.session, "worker-b", ttl=5)
        self.assertIsNotNone(lease_b)
        assert lease_b is not None
        self.assertGreater(lease_b["fence_version"], lease_a["fence_version"])

        stale = self.store.append_message(self.session, "t", "user", "from A", lease_a["fence_version"])
        self.assertFalse(stale["ok"])
        self.assertEqual(stale["reason"], "stale_fence")
        ok = self.store.append_message(self.session, "t", "user", "from B", lease_b["fence_version"])
        self.assertTrue(ok["ok"])
        self.assertEqual(len(self.store.list_messages(self.session, "t")), 1)
        self.assertEqual(len(self.store.list_messages(self.session, "other")), 0)


class QueueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.queue = JobQueue(self.path)

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_claim_ack_and_retry_dlq(self) -> None:
        job_id = self.queue.enqueue("q", {"task": "x"}, max_attempts=2)
        job = self.queue.claim("q", "w1", lease_seconds=5)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(job["id"], job_id)
        self.assertTrue(self.queue.ack(job_id, "w1"))
        self.assertEqual(self.queue.stats().get("done"), 1)

        job2 = self.queue.enqueue("q", {"task": "y"}, max_attempts=2)
        claimed = self.queue.claim("q", "w1", lease_seconds=5)
        assert claimed is not None
        self.assertEqual(claimed["id"], job2)
        self.assertEqual(self.queue.fail(job2, "w1", "boom"), "queued")
        time.sleep(0.25)  # backoff before the retry becomes claimable
        again = self.queue.claim("q", "w1", lease_seconds=5)
        assert again is not None
        self.assertEqual(again["attempts"], 2)
        self.assertEqual(self.queue.fail(job2, "w1", "boom"), "dead")

    def test_lease_expiry_reap(self) -> None:
        self.queue.enqueue("q", {"task": "z"})
        job = self.queue.claim("q", "w1", lease_seconds=0.05)
        self.assertIsNotNone(job)
        time.sleep(0.06)
        reaped = self.queue.reap_expired()
        self.assertEqual(reaped["requeued"], 1)
        again = self.queue.claim("q", "w2", lease_seconds=5)
        self.assertIsNotNone(again)


class StreamTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.events = EventStore(self.path)

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_append_replay_after(self) -> None:
        for i in range(5):
            self.assertEqual(self.events.append("s", "token", {"i": i}), i + 1)
        all_events = self.events.replay("s", 0)
        self.assertEqual([e["seq"] for e in all_events], [1, 2, 3, 4, 5])
        after = self.events.replay("s", 2)
        self.assertEqual([e["seq"] for e in after], [3, 4, 5])
        frame = self.events.format_sse(all_events[0]).decode("utf-8")
        self.assertIn("id: 1", frame)
        self.assertIn("event: token", frame)
        self.assertIn('"i": 0', frame)


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.events = EventStore(self.path)
        self.engine = RunEngine(self.path, events=self.events)

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_run_pauses_approves_with_checkpoints(self) -> None:
        run = self.engine.create_run("t", "s1", "调研 LLM 网关", budget_tokens=500)
        self.assertEqual(run["status"], "paused")
        self.assertEqual(run["step"], 2)
        self.assertIn("search", run["state"]["note"])
        self.assertEqual(run["spent_tokens"], 50)
        self.assertEqual(self.engine.tool_execution_count(run["id"]), 1)
        self.assertEqual(len(self.engine.checkpoints(run["id"])), 2)
        self.assertTrue(any(e["event_type"] == "agent.paused"
                            for e in self.events.replay(run["id"])))
        done = self.engine.approve(run["id"], True)
        self.assertEqual(done["status"], "succeeded")
        self.assertEqual(done["spent_tokens"], 70)
        self.assertIn("调研 LLM 网关", done["state"]["final"])
        self.assertEqual(self.engine.tool_execution_count(run["id"]), 1)

    def test_budget_exceeded(self) -> None:
        run = self.engine.create_run("t", "s1", "预算测试", budget_tokens=20)
        self.assertEqual(run["status"], "failed")
        self.assertEqual(run["spent_tokens"], 10)

    def test_cancel(self) -> None:
        run = self.engine.create_run("t", "s1", "取消测试")
        cancelled = self.engine.cancel(run["id"])
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(self.engine.approve(run["id"], True)["status"], "cancelled")

    def test_tool_idempotency(self) -> None:
        run = self.engine.create_run("t", "s1", "幂等测试")
        # research already called search with query="幂等测试"; calling again must hit the cache.
        self.engine._call_tool(run["id"], 1, "search", {"query": "幂等测试"})
        self.engine._call_tool(run["id"], 1, "search", {"query": "幂等测试"})
        self.assertEqual(self.engine.tool_execution_count(run["id"]), 1)


class SandboxTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = temp_db()
        self.service = SandboxService(self.path, allow_docker=False)

    def tearDown(self) -> None:
        cleanup_db(self.path)

    def test_dry_run_builds_hardened_command(self) -> None:
        run = self.service.create_run("t", "python -c 'print(1)'")
        self.assertEqual(run["status"], "dry_run")
        joined = " ".join(run["command"])
        for flag in ("--network none", "--read-only", "--cap-drop ALL", "--pids-limit",
                     "--memory 256m", "--pull=never", "--security-opt no-new-privileges"):
            self.assertIn(flag, joined)
        self.assertEqual(self.service.get_run(run["id"])["tenant_id"], "t")

    def test_docker_disabled_rejects_real_run(self) -> None:
        run = self.service.create_run("t", "echo hi", dry_run=False)
        self.assertEqual(run["status"], "rejected")


class PlatformE2ETests(unittest.TestCase):
    def setUp(self) -> None:
        self.db = temp_db()
        self.ledger = Ledger(self.db)
        for tenant in ("t1", "t2", "t3", "t4", "t5"):
            self.ledger.ensure_account(tenant, 100000)

        self.mock = mock_upstream.make_server(port=0, chunk_delay_ms=0)
        self.mock_port = self.mock.server_address[1]
        self.gateway = gateway.make_server(
            port=0,
            upstream=f"http://127.0.0.1:{self.mock_port}",
            db_path=self.db,
            rpm=100,
            retries=1,
            ledger=self.ledger,
        )
        self.gateway_port = self.gateway.server_address[1]
        self.orchestrator = orchestrator.make_server(port=0, db_path=self.db)
        self.orchestrator_port = self.orchestrator.server_address[1]
        self.sandbox = sandbox_api.make_server(port=0, db_path=self.db)
        self.sandbox_port = self.sandbox.server_address[1]

        self.threads = []
        for server, name in ((self.mock, "mock"), (self.gateway, "gateway"),
                             (self.orchestrator, "orch"), (self.sandbox, "sandbox")):
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            self.threads.append(t)

    def tearDown(self) -> None:
        for server in (self.mock, self.gateway, self.orchestrator, self.sandbox):
            server.shutdown()
            server.server_close()
        cleanup_db(self.db)

    def request(self, port: int, method: str, path: str, body: dict | None = None,
                headers: dict | None = None) -> tuple[int, dict[str, str], bytes]:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            raw = json.dumps(body).encode("utf-8") if body is not None else None
            h = {"Content-Type": "application/json"}
            if headers:
                h.update(headers)
            conn.request(method, path, body=raw, headers=h)
            resp = conn.getresponse()
            data = resp.read()
            return resp.status, dict(resp.getheaders()), data
        finally:
            conn.close()

    def test_gateway_non_stream_billing(self) -> None:
        status, _, data = self.request(
            self.gateway_port, "POST", "/v1/chat/completions",
            {"model": "mock-model", "messages": [{"role": "user", "content": "hello"}]},
            {"X-Tenant": "t1", "X-Request-Id": "req-1"},
        )
        self.assertEqual(status, 200)
        payload = json.loads(data)
        total = payload["usage"]["total_tokens"]
        balance = self.ledger.balance("t1")
        self.assertEqual(balance, 100000 - total)

        # duplicate request_id rejected
        status2, _, _ = self.request(
            self.gateway_port, "POST", "/v1/chat/completions",
            {"model": "mock-model", "messages": [{"role": "user", "content": "hello"}]},
            {"X-Tenant": "t1", "X-Request-Id": "req-1"},
        )
        self.assertEqual(status2, 409)

    def test_gateway_stream_and_rate_limit(self) -> None:
        status, headers, data = self.request(
            self.gateway_port, "POST", "/v1/chat/completions",
            {"model": "mock-model", "stream": True,
             "messages": [{"role": "user", "content": "hello"}]},
            {"X-Tenant": "t2", "X-Request-Id": "req-stream"},
        )
        self.assertEqual(status, 200)
        self.assertIn(b"data: [DONE]", data)
        self.assertIn(b"event-stream", headers.get("Content-Type", "").encode())
        self.assertLess(self.ledger.balance("t2"), 100000)

        # 429 retry path (mock-429 always 429; retries=1 -> 2 upstream calls)
        status, _, _ = self.request(
            self.gateway_port, "POST", "/v1/chat/completions",
            {"model": "mock-429", "messages": [{"role": "user", "content": "x"}]},
            {"X-Tenant": "t3", "X-Request-Id": "req-429"},
        )
        self.assertEqual(status, 429)
        self.assertEqual(self.ledger.balance("t3"), 100000)  # reservation released

        gw_stats = json.loads(self.request(self.gateway_port, "GET", "/stats")[2])
        self.assertEqual(gw_stats["upstream_429"], 2)
        self.assertEqual(gw_stats["retries"], 1)

        # separate gateway with rpm=2 to test per-tenant rate limiting
        gw2 = gateway.make_server(port=0, upstream=f"http://127.0.0.1:{self.mock_port}",
                                  db_path=self.db, rpm=2, retries=0, ledger=self.ledger)
        t = threading.Thread(target=gw2.serve_forever, daemon=True)
        t.start()
        try:
            port2 = gw2.server_address[1]
            codes = []
            for i in range(3):
                code, _, _ = self.request(
                    port2, "POST", "/v1/chat/completions",
                    {"model": "mock-model", "messages": [{"role": "user", "content": "x"}]},
                    {"X-Tenant": "t4", "X-Request-Id": f"rl-{i}"},
                )
                codes.append(code)
            self.assertEqual(codes, [200, 200, 429])
        finally:
            gw2.shutdown()
            gw2.server_close()

    def test_orchestrator_sessions_and_resume_stream(self) -> None:
        status, _, data = self.request(self.orchestrator_port, "POST", "/api/sessions",
                                       {"title": "demo"}, {"X-Tenant": "t5"})
        self.assertEqual(status, 201)
        session_id = json.loads(data)["session_id"]

        status, _, data = self.request(
            self.orchestrator_port, "POST", f"/api/sessions/{session_id}/messages",
            {"content": "你好"}, {"X-Tenant": "t5", "X-Owner": "w1"},
        )
        self.assertEqual(status, 201)
        status, _, data = self.request(self.orchestrator_port, "GET",
                                       f"/api/sessions/{session_id}/messages", headers={"X-Tenant": "t5"})
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(data)["messages"]), 1)
        # wrong tenant cannot see it
        status, _, _ = self.request(self.orchestrator_port, "GET",
                                    f"/api/sessions/{session_id}/messages", headers={"X-Tenant": "t1"})
        self.assertEqual(status, 404)

        status, _, data = self.request(self.orchestrator_port, "POST",
                                       f"/api/sessions/{session_id}/runs",
                                       {"goal": "测试可恢复流"}, {"X-Tenant": "t5"})
        self.assertEqual(status, 202)
        run_id = json.loads(data)["run_id"]

        # First connection gets only 2 events.
        status, _, first = self.request(self.orchestrator_port, "GET",
                                        f"/api/runs/{run_id}/stream?limit=2")
        self.assertEqual(status, 200)
        first_lines = [line for line in first.decode("utf-8").splitlines() if line.startswith("id:")]
        self.assertEqual(len(first_lines), 2)
        last_id = int(first_lines[-1].split(":")[1].strip())

        # Reconnect with Last-Event-ID; get the rest including run.completed.
        status, _, rest = self.request(self.orchestrator_port, "GET",
                                       f"/api/runs/{run_id}/stream",
                                       headers={"Last-Event-ID": str(last_id)})
        self.assertEqual(status, 200)
        text = rest.decode("utf-8")
        self.assertIn("event: run.completed", text)
        self.assertGreater(text.count("event: token"), 0)
        # no duplicate seq 1/2 after resume
        ids = [int(line.split(":")[1].strip()) for line in text.splitlines() if line.startswith("id:")]
        self.assertTrue(all(i > last_id for i in ids))

    def test_gateway_trace_and_metrics(self) -> None:
        trace_id = "0123456789abcdef0123456789abcdef"
        status, headers, _ = self.request(
            self.gateway_port, "POST", "/v1/chat/completions",
            {"model": "mock-model", "messages": [{"role": "user", "content": "trace me"}]},
            {"X-Tenant": "t1", "X-Request-Id": "req-trace", "X-Trace-Id": trace_id},
        )
        self.assertEqual(status, 200)
        lowered = {k.lower(): v for k, v in headers.items()}
        self.assertEqual(lowered.get("x-trace-id"), trace_id)

        expected_spans = ("gateway.request", "auth.rate_limit", "quota.reserve",
                          "upstream.call", "billing.settle")
        # gateway.request span 在响应发出后才落库，轮询等待全部 span 写完
        deadline = time.time() + 2.0
        while True:
            status, _, data = self.request(self.gateway_port, "GET", f"/api/traces/{trace_id}")
            self.assertEqual(status, 200)
            names = {s["name"] for s in json.loads(data)["spans"]}
            if all(name in names for name in expected_spans) or time.time() > deadline:
                break
            time.sleep(0.02)
        for expected in expected_spans:
            self.assertIn(expected, names)

        status, _, data = self.request(self.gateway_port, "GET", "/metrics")
        self.assertEqual(status, 200)
        text = data.decode("utf-8")
        self.assertIn("xiaoyun_gateway_requests_total", text)
        self.assertIn("xiaoyun_gateway_settled_tokens_total", text)

    def test_orchestrator_agent_run_hitl(self) -> None:
        status, _, data = self.request(self.orchestrator_port, "POST", "/api/sessions",
                                       {"title": "agent"}, {"X-Tenant": "t5"})
        self.assertEqual(status, 201)
        session_id = json.loads(data)["session_id"]

        status, _, data = self.request(
            self.orchestrator_port, "POST", f"/api/sessions/{session_id}/agent-runs",
            {"goal": "调研架构", "budget_tokens": 500}, {"X-Tenant": "t5"},
        )
        self.assertEqual(status, 201)
        run = json.loads(data)["run"]
        self.assertEqual(run["status"], "paused")
        self.assertEqual(run["pending"]["kind"], "approval")
        run_id = run["id"]

        # stream has started/paused events
        status, _, data = self.request(self.orchestrator_port, "GET",
                                       f"/api/runs/{run_id}/stream")
        self.assertEqual(status, 200)
        self.assertIn(b"agent.paused", data)

        # wrong tenant cannot read or approve
        status, _, _ = self.request(self.orchestrator_port, "GET",
                                    f"/api/agent-runs/{run_id}", headers={"X-Tenant": "t1"})
        self.assertEqual(status, 404)
        status, _, _ = self.request(self.orchestrator_port, "POST",
                                    f"/api/agent-runs/{run_id}/approve",
                                    {"approved": True}, {"X-Tenant": "t1"})
        self.assertEqual(status, 404)

        status, _, data = self.request(self.orchestrator_port, "POST",
                                       f"/api/agent-runs/{run_id}/approve",
                                       {"approved": True}, {"X-Tenant": "t5"})
        self.assertEqual(status, 200)
        done = json.loads(data)["run"]
        self.assertEqual(done["status"], "succeeded")
        self.assertIn("调研架构", done["state"]["final"])

    def test_sandbox_api_dry_run_and_tenant_isolation(self) -> None:
        status, _, data = self.request(
            self.sandbox_port, "POST", "/api/sandbox/runs",
            {"cmd": "python -c 'print(1)'"}, {"X-Tenant": "t5"},
        )
        self.assertEqual(status, 201)
        run = json.loads(data)["run"]
        self.assertEqual(run["status"], "dry_run")
        self.assertIn("--network none", " ".join(run["command"]))
        run_id = run["id"]

        status, _, _ = self.request(self.sandbox_port, "GET",
                                    f"/api/sandbox/runs/{run_id}", headers={"X-Tenant": "t5"})
        self.assertEqual(status, 200)
        status, _, _ = self.request(self.sandbox_port, "GET",
                                    f"/api/sandbox/runs/{run_id}", headers={"X-Tenant": "t1"})
        self.assertEqual(status, 404)
        status, _, _ = self.request(
            self.sandbox_port, "POST", "/api/sandbox/runs",
            {"cmd": "echo hi", "dry_run": False}, {"X-Tenant": "t5"},
        )
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main()
