# 02 LLM 网关 Demo

纯 Python 标准库，无需安装依赖。

## 文件

- `mock_upstream.py`：模拟 OpenAI 兼容上游，支持正常/慢响应/429/500/401、流式 SSE、token usage。
- `mini_gateway.py`：迷你网关，支持 SSE 透传、按租户令牌桶限流、错误分类重试、`Retry-After`。

## 启动

```bash
cd 进阶版/02-LLM网关/demo

# 终端 A
python3 mock_upstream.py --port 9100 --chunk-delay-ms 5

# 终端 B
python3 mini_gateway.py --port 9200 --upstream http://127.0.0.1:9100 --rpm 5 --retries 2
```

## 验证

```bash
# 1. 健康检查
curl -s http://127.0.0.1:9200/health

# 2. 非流式
curl -s -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: t1' \
  -d '{"model":"mock-model","messages":[{"role":"user","content":"你好"}]}'

# 3. 流式（重点看逐块输出与 data: [DONE]）
curl -sN -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: t2' \
  -d '{"model":"mock-model","stream":true,"messages":[{"role":"user","content":"你好"}]}'

# 4. 401 不重试
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: t3' \
  -d '{"model":"mock-401","messages":[{"role":"user","content":"x"}]}'

# 5. 429 重试：rpm=5 时大约 2 秒后返回 429（1s + 1s Retry-After）
curl -s -o /dev/null -w 'status=%{http_code}\n' -X POST http://127.0.0.1:9200/v1/chat/completions \
  -H 'Content-Type: application/json' -H 'X-Tenant: t4' \
  -d '{"model":"mock-429","messages":[{"role":"user","content":"x"}]}'

# 6. 查看统计
curl -s http://127.0.0.1:9200/stats

# 7. 租户限流（rpm=5）：连续 7 次，预期前 5 次 200，后 2 次 429
for i in 1 2 3 4 5 6 7; do
  curl -s -o /dev/null -w '%{http_code} ' -X POST http://127.0.0.1:9200/v1/chat/completions \
    -H 'Content-Type: application/json' -H 'X-Tenant: rl' \
    -d '{"model":"mock-model","messages":[{"role":"user","content":"x"}]}'
done; echo
```

实测结果（供对照）：

- 非流式返回 JSON，带 `usage`；
- 流式逐块返回，最后有 `data: [DONE]`；
- `mock-401` 立即返回 401，不重试；
- `mock-429` 重试 2 次（共 3 次上游请求），约 2 秒后返回 429；
- `/stats` 显示 `retries: 2`、`upstream_429: 3`；
- 租户 `rl` 连续 7 次：`200 200 200 200 200 429 429`。

## 动手实验

1. **改 `--retries`**：设为 0 / 2 / 5，观察 `mock-429` 的耗时与上游请求放大倍数。
2. **关掉 `Retry-After` 解析**（把 `parse_retry_after` 改成固定 0.1 秒），观察耗时变化 —— 这就是生产中「忽略 Retry-After」的缩小版。
3. **加一个 `mock-slow` 请求**：把 `--timeout` 改成 1 秒，观察网关返回 502 而不是无限等待。
4. **SSE 缓冲对比**：在 `_relay_stream` 里去掉 `self.wfile.flush()`，观察 curl 是否变成最后一次性输出。
5. **多租户**：用一个租户连续打 50 次、另一个租户同时打 1 次，观察是否被 noisy neighbor 影响；再思考生产要把令牌桶放 Redis 的哪里。
6. **客户端断开**：流式请求中途按 Ctrl+C，观察网关/上游日志与连接是否释放。

## 这个 demo 故意没做什么

- 令牌桶是单进程内存实现——多实例会各算各的，生产要用 Redis Lua；
- 没有真实计费/账本，只透传 `usage`；
- 没有熔断、路由、语义缓存、完整观测；
- 流中断后不会自动续传（生产要事件日志 + `Last-Event-ID`）。

这些缺口分别对应 02 模块的第 2-4 章和 03 模块。
