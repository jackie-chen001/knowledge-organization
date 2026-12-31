# 第 3 章 HTTP 缓存与实时通道

> 模块：08-后端与系统设计  
> 预计时间：2.5 小时  
> 相关 demo：[../07-前端工程进阶/demo/security_demo.py](../07-前端工程进阶/demo/security_demo.py)

---

## 3.1 线上问题卡片

- 发布新版本后，用户还看到旧页面（HTML 被强缓存）；
- 接口被 CDN 缓存，不同用户看到别人的数据（缓存键没带 Cookie/Origin）；
- SSE 接口上了 Nginx 后，事件被攒成一批才出来；
- 产品要实时协作，团队直接上 WebSocket，结果运维和断线重连一团糟。

**HTTP 缓存和实时通道都是协议层面的架构决策。**

---

## 3.2 HTTP 语义速查

- **安全方法**：GET/HEAD/OPTIONS/TRACE；
- **幂等方法**：PUT/DELETE + 安全方法；
- `POST` 在无法判断原请求是否生效时不应自动重试；
- 条件请求：`ETag` + `If-None-Match` → 未变返回 304；`Last-Modified` + `If-Modified-Since`；
- `Vary` 决定哪些请求头影响响应（如 `Accept-Encoding`、`Origin`）。

---

## 3.3 缓存策略

| 响应 | 建议 |
| --- | --- |
| 带哈希的 JS/CSS | `Cache-Control: public, max-age=31536000, immutable` |
| HTML / 未哈希资源 | `Cache-Control: no-cache` + `ETag` |
| 个性化/敏感接口 | `Cache-Control: private, no-store` |
| 共享缓存/CDN | `s-maxage`、`stale-while-revalidate`（需接受短时陈旧） |

- `no-cache` ≠ 不存，而是用前必须验证；
- `no-store` 才是不存；
- 304 会更新缓存头并重新计算新鲜度；
- 反射 `Origin` 的响应必须正确设置 `Vary: Origin`；
- CDN 缓存键、刷新机制要单独设计。

---

## 3.4 实时通道：SSE vs WebSocket

| 维度 | SSE | WebSocket |
| --- | --- | --- |
| 方向 | 服务端 → 客户端（请求仍 HTTP POST） | 全双工 |
| 协议 | HTTP，穿透代理容易 | Upgrade，代理需配置 |
| 重连 | `EventSource` 自带 + `Last-Event-ID` | 自己实现 |
| 二进制 | 文本 | 支持 |
| 适合 | LLM 流式、通知、状态推送 | 协作编辑、聊天、游戏 |

常见问题：

- SSE 被代理缓冲：`X-Accel-Buffering: no`、`Cache-Control: no-cache`、Nginx `proxy_buffering off`；
- 长时间无数据被中间设备断开：心跳（注释行 `:` 或周期事件）；
- 断线续传：事件 ID + 服务端事件日志；
- WebSocket 需要 `proxy_read_timeout` > 心跳、Upgrade/Connection 头。

---

## 3.5 HTTP/2 与 HTTP/3

- HTTP/1.1：持久连接但应用层队头阻塞；
- HTTP/2：二进制分帧、多路复用，但 TCP 丢包阻塞所有流；
- HTTP/3：基于 QUIC/UDP，独立流、TLS 1.3、连接迁移；需要 UDP 443 和边缘支持；
- Nginx 1.25.1+ 用 `http2 on;`；HTTP/3 仍偏实验/灰度，生产可交给成熟 CDN/边缘。

---

## 3.6 动手实验

1. 运行 `security_demo.py`，看 `immutable`、`no-cache+ETag` 304、`no-store` 的 Network 表现；
2. 给 `/api/orders` 设计缓存头：列表和详情分别用什么？如何避免跨租户串缓存？
3. 用 `curl -i` 看 `Vary`、`ETag`、`Cache-Control`；
4. 用 Nginx 配 SSE（`proxy_buffering off`）并用 `curl -N` 对比开/关；
5. 写一份「SSE vs WebSocket」选型报告：按业务场景各选一个并说明代价。

---

## 3.7 深入阅读

- [RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)｜[RFC 9111 HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html)｜[RFC 9113 HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html)｜[RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html)
- [MDN HTTP Caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)｜[MDN CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)｜[MDN SSE](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events)｜[MDN WebSockets API](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
- [HTML Standard: SSE](https://html.spec.whatwg.org/multipage/server-sent-events.html)｜[Nginx WebSocket Proxying](https://nginx.org/en/docs/http/websocket.html)

---

## 3.8 发散思考

1. `no-cache` 和 `no-store` 在发布/敏感接口上分别怎么用？
2. 动态接口被 CDN 缓存了，怎么定位？如何设计缓存键？
3. 为什么 `Vary: Origin` 漏了会造成安全问题？
4. SSE 断线重连怎么保证不丢不重？`Last-Event-ID` 之外还需要什么？
5. 什么时候该用 WebSocket？用 SSE + HTTP POST 能替代吗？
6. HTTP/2 什么时候反而比 HTTP/1.1 慢？HTTP/3 值不值得迁移？

---

## 本章小结

- 理解 HTTP 安全/幂等语义与条件请求；
- 缓存策略按资源类型设计，注意 `Vary` / 私有 / 共享缓存；
- SSE 适合单向流式，WebSocket 适合双向实时；代理缓冲和重连要设计；
- HTTP/2/3 是传输层取舍，不是「越新越好」。
