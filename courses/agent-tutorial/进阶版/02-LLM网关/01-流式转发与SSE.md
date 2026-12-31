# 第 1 章 流式转发与 SSE

> 模块：02-LLM网关  
> 对应项目：V1 网关  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`services/gateway.py::_relay_stream`）  
> 预计时间：2 小时  
> 配套 demo：[demo/README.md](demo/README.md)

---

## 1.1 线上问题卡片

前端反馈：点了「发送」之后转圈 8 秒，然后整段回答一次性蹦出来，像卡了一样。

你本地用 `curl` 看模型 API 是一个字一个字返回的。问题出在中间多了一层代理：

- Nginx 默认开着 `proxy_buffering`；
- 网关把上游响应整包读完再转发；
- 网关在流式响应上加了 gzip 缓冲；
- 事件循环被同步日志/JSON 序列化阻塞，块越小越明显。

用户感知不到「流式」，体验直接退化为「等 8 秒」。

---

## 1.2 SSE 是什么

OpenAI 兼容的流式对话通常用 **SSE（Server-Sent Events）**：

```
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache

data: {"id":"chatcmpl-...","choices":[{"delta":{"content":"你"}}]}

data: {"id":"chatcmpl-...","choices":[{"delta":{"content":"好"}}]}

data: {"id":"chatcmpl-...","choices":[{"delta":{},"finish_reason":"stop"}],"usage":{...}}

data: [DONE]
```

要点：

- 每个事件以 `data:` 开头，通常以两个换行结束；
- 最后一条通常是 `data: [DONE]`（OpenAI 兼容约定）；
- 服务端可以在同一个连接里持续推送多行；
- 浏览器端 `EventSource` 会自动重连并带上 `Last-Event-ID`（如果服务端发了 `id:` 字段）；
- 我们用 `fetch` + `ReadableStream` 自己解析也是常见做法。

### SSE vs WebSocket

| 维度 | SSE | WebSocket |
| --- | --- | --- |
| 方向 | 服务端 → 客户端单向（请求仍走 HTTP POST） | 全双工 |
| 协议 | 普通 HTTP，穿透代理容易 | 需要 Upgrade，部分代理/网关需配置 |
| 自动重连 | `EventSource` 自带 | 需自己实现 |
| 二进制 | 文本 | 支持二进制 |
| 适用 | LLM 流式输出、通知 | 实时协作、双向控制 |

对「请求-响应式」LLM 流式输出，SSE 更简单、更兼容。

---

## 1.3 网关的职责

一个 LLM 网关面对流式请求，不只是「转发字节」，还要处理：

1. **缓冲控制**：禁掉反向代理、CDN、网关自身的缓冲；
2. **超时分层**：连接超时、首字节超时、流空闲超时、总时长；
3. **取消传播**：客户端断开时，及时关闭上游连接，停止计费/占用；
4. **错误语义**：如果已经输出部分内容，上游断了，不能假装 200 正常结束；
5. **TTFT 观测**：从请求到第一个有效事件的时间；
6. **流式 usage**：有些上游在最后一个 chunk 才给 `usage`，需要解析并计量；
7. **背压**：客户端读得慢时，不能无限缓冲把网关内存撑爆。

> 记住：一旦向客户端输出了部分内容，就不能「透明重试」了。重试只能发生在输出第一个字节之前。

---

## 1.4 缓冲：最常见的坑

### Nginx

```nginx
location /v1/ {
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 3600s;
    proxy_http_version 1.1;
    proxy_set_header Connection "";
    proxy_pass http://gateway;
}
```

### 应用响应头

网关返回 SSE 时至少带：

```
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache
X-Accel-Buffering: no
```

`X-Accel-Buffering: no` 是给 Nginx 的信号；不同代理/云网关可能有自己的配置，需要逐个验证。

### 网关本身不要整包读取

下面这种写法会把流式变成非流式：

```python
# 错误：把整个响应读完再返回
body = upstream_response.read()
return Response(content=body, media_type=upstream_content_type)

# 正确：逐块读取并立即 flush
while chunk := upstream_response.read1(1024):
    yield chunk
```

`demo/mini_gateway.py` 的 `_relay_stream()` 就是逐块 `read1(1024)` 并 `wfile.flush()`。

---

## 1.5 超时分层

一个流式请求至少有四种超时：

| 超时 | 含义 | 典型值（示例） |
| --- | --- | --- |
| connect | 连上上游 | 1-3s |
| first-byte / header | 上游返回响应头/首个字节 | 5-15s |
| idle | 两个 chunk 之间最长等待 | 30-60s |
| total | 整个请求最长时长 | 5-30 分钟（按业务） |

注意：

- 只设 `total` 不设 `idle`：上游卡住时一直占着连接；
- 只设 `connect`：模型慢响应时请求无限堆积；
- 超时时间必须小于上游/调用方的 deadline，层层递减，不能「下层比上层还长」。

Python 的 `http.client` / `httpx` 超时要分别配置 connect/read/write/pool；`requests` 的 `timeout=(connect, read)` 也不是总超时。

---

## 1.6 取消传播

客户端断开（用户关页面、网络断）时：

- 如果网关不取消上游，上游还在生成 token，钱在烧，连接还占着；
- 需要在读取循环里检测 `BrokenPipeError`/`ConnectionResetError`，退出时关闭上游连接；
- 更完善的做法：把取消信号传递到 Agent 编排层、沙箱进程、工具调用（见 03/04 模块）。

`mini_gateway.py` 在客户端写失败时捕获 `BrokenPipeError` 并返回，`finally` 关闭上游连接。

---

## 1.7 流中断的错误语义

假设已经输出了 50% 的内容，上游连接断了：

- 直接把连接关掉，客户端可能以为「正常结束」；
- 写一条 `data: {"error": {...}}` 事件，再关闭；
- 不要伪造 `[DONE]`；
- 客户端要能区分「完整结束」和「被截断」。

参考真实问题：

- Portkey #1797：上游中途断开，网关向客户端正常结束 200，无 error event、无 `[DONE]`；
- APISIX `ai-proxy` 中途失败直接关连接、不发 `[DONE]`；
- LiteLLM #46276：事件循环被大响应 gzip 阻塞，导致探针/liveness 延迟。

课程里我们会把「可恢复流」放到 03 模块：用事件 ID、`Last-Event-ID`、Redis Streams 存事件，支持断线续传。

---

## 1.8 TTFT 怎么测

TTFT（Time To First Token）≠ 请求总耗时。

- 服务端：记录「收到请求」到「解析出第一个 content delta」的时间；
- 网关：记录「转发请求」到「向客户端写出第一个 SSE 事件」的时间；
- 压测：k6 普通 HTTP 指标看不到 TTFT，需要自定义指标或用专门脚本；
- 监控：在 trace/span 里记录 `llm.first_token_ms`。

建议埋点：

```
gateway.request.start
  ├─ upstream.request.start
  ├─ upstream.first_byte
  ├─ stream.first_token   ← TTFT
  └─ stream.end / stream.error / client.disconnect
```

---

## 1.9 动手实验

用 02 模块的 demo：

```bash
cd 进阶版/02-LLM网关/demo
python3 mock_upstream.py --port 9100 --chunk-delay-ms 5
python3 mini_gateway.py --port 9200 --upstream http://127.0.0.1:9100 --rpm 100000
```

1. 流式请求 `mock-model`，确认逐块返回并出现 `[DONE]`；
2. 在 `_relay_stream()` 里注释掉 `flush()`，对比 `curl -N` 的输出时机；
3. 把 `mock_upstream.py` 的 `--chunk-delay-ms` 改成 500，看整段耗时；
4. 流式请求中途 Ctrl+C，查看网关/上游日志和 `docker ps`/连接状态；
5. 用 `mock-429` 观察在「还没输出任何内容」时重试是安全的；思考已经输出后断流为何不能重试。

---

## 1.10 方案对比

| 方案 | 优点 | 代价 | 适合 |
| --- | --- | --- | --- |
| 自写 Python 网关 | 灵活、易改、与业务代码同栈 | GIL/事件循环阻塞、需要自己优化 | 教学、早期、低到中并发 |
| Go 网关（New API 等） | 并发模型简单、内存可控 | 业务二次开发/协议适配成本 | 中高并发、独立网关团队 |
| Envoy/Higress 插件 | 数据面成熟、生态强 | 配置复杂、Wasm 调试 | 已有 K8s/Envoy 体系 |
| 直接调上游 SDK | 最简单 | 无多租户、无治理、无统一观测 | 个人脚本/原型 |

---

## 1.11 发散思考

1. 如果上游只支持非流式，你会怎样给前端做「伪流式」？代价是什么？
2. 客户端读得很慢，网关缓冲区涨到 1GB，你会丢弃、断开还是限速？
3. 流式响应中，usage 只在最后一个 chunk 出现，如果连接在第 90% 断了，怎么计费？
4. `[DONE]` 应该由上游透传，还是由网关生成？两者在什么情况下不一致？
5. 如果要用 WebSocket 替代 SSE，哪些问题会消失、哪些会变复杂？

---

## 本章小结

- SSE 是 LLM 流式的默认选择；网关必须逐块转发并 flush；
- 关掉代理/自身缓冲，否则用户看到「等半天一次性蹦出」；
- 超时要分层：connect / first-byte / idle / total；
- 客户端断开要取消上游；已输出部分内容后不能透明重试；
- TTFT 要单独观测，不能只看总耗时。

下一章：[第 2 章 多租户限流与配额](02-多租户限流与配额.md)
