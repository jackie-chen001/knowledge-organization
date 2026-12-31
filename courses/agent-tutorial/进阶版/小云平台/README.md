# 小云平台（零依赖教学版）

> 进阶版贯穿项目的可运行骨架：从基础版单机助手演进到 **LLM 网关 + 会话/计费 + 可恢复流 + 队列**。
> 只用 Python 标准库（SQLite + `http.server`），不需要安装任何依赖。

---

## 1. 一条命令启动

```bash
cd 进阶版/小云平台
python3 platform.py
```

启动 3 个服务：

| 服务 | 地址 | 作用 |
| --- | --- | --- |
| mock 上游 | `http://127.0.0.1:9100` | 模拟 LLM 上游（正常/429/500/慢响应/SSE/usage） |
| 网关 | `http://127.0.0.1:9200` | 鉴权(租户头)、限流、预扣/结算、SSE 透传、重试分类 |
| 编排服务 | `http://127.0.0.1:9300` | 会话、消息、租约/fencing、可恢复流、Agent run/HITL |
| 沙箱服务 | `http://127.0.0.1:9400` | 加固 `docker run` 命令构建；默认 dry-run，`--allow-docker` 才真实执行 |

数据存在 `xiaoyun.db`（SQLite，默认自动创建）。

---

## 2. 架构

```
                 ┌────────────────────────────┐
浏览器/脚本 ───▶ │ gateway :9200              │
                 │  - 租户 / 限流              │
                 │  - reserve → settle         │
                 │  - SSE 透传 / 429 重试      │
                 └──────────┬─────────────────┘
                            │ HTTP
                            ▼
                 ┌────────────────────────────┐
                 │ mock upstream :9100        │
                 └────────────────────────────┘

                 ┌────────────────────────────┐
                 │ orchestrator :9300         │
                 │  - sessions / messages      │
                 │  - lease + fence_version    │
                 │  - stream_events / resume   │
                 │  - agent run / HITL         │
                 └──────────┬─────────────────┘
                            ▼
                     SQLite: xiaoyun.db

                 ┌────────────────────────────┐
浏览器/脚本 ───▶ │ sandbox :9400              │
                 │  - 加固 docker 命令构建      │
                 │  - dry-run / --allow-docker │
                 └──────────┬─────────────────┘
                            ▼
                     SQLite: xiaoyun.db
```

代码分层：

| 文件 | 作用 | 对应章节 |
| --- | --- | --- |
| `lib/ledger.py` | 账户、预扣/结算/释放、幂等、账本流水 | 02 模块第 3 章 |
| `lib/rate_limit.py` | 按租户令牌桶（单进程版；生产用 Redis Lua） | 02 模块第 2 章 |
| `lib/store.py` | 会话/消息、租约、fencing version | 03 模块第 1-2 章 |
| `lib/streams.py` | 事件日志、`Last-Event-ID` 重放 | 03 模块第 3 章 |
| `lib/queue.py` | 任务队列：lease / ack / retry / DLQ / reap | 03 模块第 3 章 |
| `lib/engine.py` | Agent run 状态机：checkpoint、HITL、预算、幂等工具、乐观锁 | 04 模块第 2-3 章 |
| `lib/sandbox.py` | 沙箱命令构建 + dry-run/Docker 执行封装 | 05 模块第 1 章 |
| `lib/trace.py` | trace/span、W3C traceparent 解析、SQLite span store | 05 模块第 3 章 |
| `services/mock_upstream.py` | 可注入故障的 mock 上游 | 01/02 模块 |
| `services/gateway.py` | V1 网关实现 + trace/metrics | 02 模块 |
| `services/orchestrator.py` | V2/V3 编排、可恢复流、Agent run/HITL | 03/04 模块 |
| `services/sandbox_api.py` | 沙箱 HTTP API（默认 dry-run） | 05 模块 |
| `platform.py` | 启动入口 | — |
| `tests/test_platform.py` | 19 个单元/端到端测试 | 全部 |

---

## 3. 手动验证

### 3.1 健康检查

```bash
curl -s http://127.0.0.1:9200/health
curl -s http://127.0.0.1:9300/health
```

### 3.2 非流式对话 + 计费

```bash
curl -s -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -H 'X-Request-Id: demo-1' \
  -d '{"model":"mock-model","messages":[{"role":"user","content":"你好"}]}'

curl -s http://127.0.0.1:9200/api/balance/demo
```

预期：返回 `usage`；余额 = `100000 - usage.total_tokens`（因为预扣估算 65 后按实际用量结算退款）。同一 `X-Request-Id` 再发一次返回 409（幂等保护）。

### 3.3 流式对话

```bash
curl -sN -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -H 'X-Request-Id: demo-stream' \
  -d '{"model":"mock-model","stream":true,"messages":[{"role":"user","content":"你好"}]}'
```

预期：逐块 `data: {...}`，最后 `data: [DONE]`；完成后余额按 usage 结算。

### 3.4 错误分类 / 429 重试

```bash
# mock-429：网关按 Retry-After 重试 1 次（默认 --retries 2）
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -H 'X-Request-Id: demo-429' \
  -d '{"model":"mock-429","messages":[{"role":"user","content":"x"}]}'

curl -s http://127.0.0.1:9200/stats
# mock-401：不重试，立即返回 401；预扣额度被释放
```

### 3.5 会话、租约与可恢复流

```bash
# 创建会话
SID=$(curl -s -X POST http://127.0.0.1:9300/api/sessions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' \
  -d '{"title":"demo"}' | python3 -c 'import sys,json; print(json.load(sys.stdin)["session_id"])')
echo "$SID"

# 写一条消息
curl -s -X POST "http://127.0.0.1:9300/api/sessions/$SID/messages" \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -H 'X-Owner: w1' \
  -d '{"content":"你好"}'

# 创建 run（生成流事件）
curl -s -X POST "http://127.0.0.1:9300/api/sessions/$SID/runs" \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' \
  -d '{"goal":"测试可恢复流"}'

# 只取前 2 个事件
curl -s "http://127.0.0.1:9300/api/runs/<run_id>/stream?limit=2"

# 带 Last-Event-ID 重连续传（此时应收到剩余事件，包含 run.completed）
curl -s "http://127.0.0.1:9300/api/runs/<run_id>/stream" -H 'Last-Event-ID: 2'
```

### 3.6 Agent 运行：HITL + checkpoint + 幂等工具（V3）

```bash
# 先创建一个会话，拿到 SID（同上）
curl -s -X POST http://127.0.0.1:9300/api/sessions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -d '{"title":"agent"}'

# 创建 agent run：plan -> research(工具) -> approve(暂停)
RUN=$(curl -s -X POST "http://127.0.0.1:9300/api/sessions/$SID/agent-runs" \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' \
  -d '{"goal":"调研架构","budget_tokens":500}')
echo "$RUN"
# 预期 status=paused, pending.kind=approval, spent_tokens=50

# 查看 run / checkpoint / 事件流
curl -s http://127.0.0.1:9300/api/agent-runs/<run_id> -H 'X-Tenant: demo'
curl -s http://127.0.0.1:9300/api/runs/<run_id>/stream

# 审批恢复
curl -s -X POST http://127.0.0.1:9300/api/agent-runs/<run_id>/approve \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -d '{"approved":true}'
# 预期 status=succeeded, state.final 包含目标
```

### 3.7 沙箱服务（V4，默认 dry-run）

```bash
curl -s -X POST http://127.0.0.1:9400/api/sandbox/runs \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' \
  -d '{"cmd":"python -c \"print(1)\""}'
```

预期：`status=dry_run`，`command` 包含 `--network none`、`--read-only`、`--cap-drop ALL`、`--pids-limit` 等。  
真实执行需要启动 `platform.py --allow-docker` 且本机已有对应镜像（脚本 `--pull=never`，不会自动下载）；默认模式会返回 403 拒绝。

### 3.8 追踪与指标（V5 轻量版）

```bash
# 带 trace id 请求
curl -i -s -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: demo' -H 'X-Request-Id: trace-1' \
  -H 'X-Trace-Id: demo-trace' \
  -d '{"model":"mock-model","messages":[{"role":"user","content":"trace me"}]}'

# 查看 span
curl -s http://127.0.0.1:9200/api/traces/demo-trace
# 看 gateway.request / auth.rate_limit / quota.reserve / upstream.call / billing.settle

# Prometheus 文本格式指标
curl -s http://127.0.0.1:9200/metrics
```

### 3.9 运行测试

```bash
cd 进阶版/小云平台
python3 -m unittest discover -s tests -v
```

当前 **19 个测试全部通过**，覆盖：

- 账本 reserve/settle/release、幂等、并发不超扣；
- 令牌桶突发与补充；
- 会话租约过期、fencing 拒绝陈旧写入；
- 队列 ack/重试/DLQ/租约回收；
- 事件追加与 `Last-Event-ID` 重放；
- 网关非流式计费、流式 SSE、429 重试与释放、租户限流；
- 网关 trace span 记录与 `/metrics`；
- 编排服务会话创建/消息、跨租户 404、流式断点续传；
- Agent run 暂停/审批/checkpoint/预算/取消/工具幂等；
- 沙箱 dry-run 命令构建、禁止真实 Docker、租户隔离。

---

## 4. 这个版本故意没做什么

| 没做 | 为什么 | 对应章节/demo |
| --- | --- | --- |
| 真实 LLM / 真实 API Key | 避免费用与不可控限流 | `mock_upstream`；02 模块 |
| Redis 分布式限流 | 零依赖运行；已有 Lua 脚本但未实跑 | `03-并发与状态/demo/redis_rate_limit.lua`；02 模块第 2 章 |
| Postgres | 先用 SQLite 降低启动门槛；schema 已给但未实跑 | `sql/schema.sql`；03 模块第 1 章 |
| 完整多 Agent 拓扑 / 框架对照 | 平台内置 V3 教学切片（plan→research→approve→finalize）；更完整的编排对照在独立 demo | `lib/engine.py`、`04-多智能体/demo/mini_orchestrator.py` |
| 真实 Docker 沙箱执行 | 平台有沙箱 API，默认 dry-run；真实执行需 `--allow-docker` 且本地镜像，本机未实跑 | `lib/sandbox.py`、`05-平台与沙箱/demo/sandbox_runner.py` |
| 真实 OTel/Prometheus | 平台有轻量 span store、`/api/traces`、`/metrics`；未接 OTel SDK/Prometheus | `lib/trace.py`、05 模块第 3 章 |
| 生产级鉴权 | 当前只按 `X-Tenant` 演示 | 02/05 模块 |

---

## 5. 与模块的对应关系

| 章节/模块 | 小云平台里对应的代码/接口 |
| --- | --- |
| 01 架构基础 | `platform.py` 启动拓扑；`scripts/load_test.py` 基线压测 |
| 02-01 流式转发 | `services/gateway.py::_relay_stream` |
| 02-02 限流配额 | `lib/rate_limit.py`、`gateway.py` 429 分支 |
| 02-03 计费一致性 | `lib/ledger.py`、`gateway.py` reserve/settle |
| 02-04 路由回退 | `gateway.py` 的 429/5xx 重试与释放 |
| 03-01 持久化 | `lib/store.py`、`lib/streams.py`、`sql/schema.sql` |
| 03-02 锁/租约 | `lib/store.py::acquire_lease` / `append_message` |
| 03-03 队列/续流 | `lib/queue.py`、`lib/streams.py`、`orchestrator.py` |
| 04 多智能体 | `lib/engine.py`、`orchestrator.py` 的 `/api/agent-runs`；完整引擎对照 `../04-多智能体/demo/mini_orchestrator.py` |
| 05 沙箱 | `lib/sandbox.py`、`services/sandbox_api.py`；Docker 上限对照 `../05-平台与沙箱/demo/sandbox_runner.py` |
| 05 可观测性 | `lib/trace.py`、`gateway.py` `/api/traces`、`/metrics`；trace 演示 `../05-平台与沙箱/demo/trace_demo.py` |

---

## 6. 演进到生产

1. 把 `lib/ledger.py` / `lib/store.py` / `lib/streams.py` 的 SQLite 实现换成 Postgres（参考 `sql/schema.sql`）；
2. 把 `lib/rate_limit.py` 换成 Redis Lua（参考 `03-并发与状态/demo/redis_rate_limit.lua`）；
3. 把 `lib/queue.py` 换成 Redis Streams / NATS JetStream；
4. 把 `services/gateway.py` 换成 FastAPI/Go/Envoy 等生产网关，保留同一套接口契约；
5. 把 `lib/engine.py` 的演示 run 换成完整编排/多 Agent 引擎（04 模块），把 `lib/sandbox.py` 换成真正的 microVM/gVisor 控制面（05 模块）；
6. 把 `lib/trace.py` 接到 OpenTelemetry，把 `/metrics` 接到 Prometheus，并补 CI（`.github/workflows/agent-tutorial-tests.yml` 已接基础测试）。

每一步都对应一篇章节和 ADR，不要一次全换。
