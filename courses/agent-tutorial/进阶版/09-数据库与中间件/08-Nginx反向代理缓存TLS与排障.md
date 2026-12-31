# 第 8 章 Nginx：反向代理、缓存、TLS 与排障

> 模块：09-数据库与中间件  
> 预计时间：3.5 小时  
> 配套样例：[demo/nginx.conf.example](demo/nginx.conf.example)

---

## 8.1 线上问题卡片

- 流式接口上线后，前端 8 秒一次性蹦出全部内容；
- SSE/WebSocket 连接 60 秒后被断开；
- 配了 `limit_req` 但多实例限流失效，还能被伪造 XFF 绕过；
- `curl` 报证书链错误，浏览器却正常；
- 上游返回 502，日志看不出是连接拒绝还是超时。

**Nginx 是最常被「复制配置」却最少被理解的组件。**

---

## 8.2 架构与生命周期

- master + worker；事件驱动；
- `worker_connections` 包含客户端与上游连接，不是「最大客户端数」；
- `nginx -t` 校验；`nginx -s reload` 平滑：新 worker 启动，旧 worker 服务完已有连接后退出；
- `worker_shutdown_timeout` 超时强断；
- 长连接/SSE/WS 在 reload 时会留在旧 worker，客户端需重连。

---

## 8.3 location 与 proxy_pass

匹配顺序：`=` 精确 → 最长前缀（`^~` 跳过正则）→ 按顺序正则 → 最长前缀。

```nginx
location /api/ {
    proxy_pass http://app/;   # /api/users -> /users
}
location /api2/ {
    proxy_pass http://app;    # 保留 /api2/users
}
```

- 带 URI 会替换 location 部分，不带则保留；
- 正则/命名 location 里 `proxy_pass` 不应带 URI；
- `proxy_set_header` 默认 `Host $proxy_host`，常需 `Host $host`；
- **继承规则**：当前层级定义了某类指令，就不再继承上一级（`add_header`、`proxy_set_header`、`limit_req` 等）。

---

## 8.4 上游、负载均衡与重试

```nginx
upstream app {
    zone app_state 64k;
    least_conn;
    server 127.0.0.1:3001 max_fails=3 fail_timeout=10s;
    server 127.0.0.1:3002 max_fails=3 fail_timeout=10s;
    server 127.0.0.1:3003 backup;
    keepalive 32;
}
```

- 默认加权轮询；`least_conn`、`hash`、`ip_hash` 等；
- 被动健康检查 `max_fails/fail_timeout`；单 server 时这些参数无效；主动 `health_check` 是商业模块；
- `proxy_next_upstream` 默认 `error timeout`；要重试 5xx/429 需显式列出；
- **非幂等方法（POST/PATCH）默认不重试**；`non_idempotent` 需谨慎并配合幂等键；
- 只在尚未向客户端发送响应时可以切换上游；流式已输出后不能重试；
- `max_fails` 的 `fail_timeout` 后冷却恢复。

---

## 8.5 超时与缓冲

超时是相邻 I/O 间隔，不是总时长：

- 客户端：`client_header_timeout`、`client_body_timeout`、`send_timeout`、`keepalive_timeout`；
- 上游：`proxy_connect_timeout`、`proxy_send_timeout`、`proxy_read_timeout`；
- 外层超时 > 内层；`proxy_read_timeout` 对流式只要持续有数据会不断重置。

缓冲：

- `proxy_buffering on` 默认：尽快读完上游缓存，客户端可能看到攒批；
- SSE/流式：`proxy_buffering off`、`proxy_cache off`、`gzip off`，或上游返回 `X-Accel-Buffering: no`；
- `proxy_request_buffering off` 边收边发，但请求体发出后不能失败转移；
- `proxy_buffer_size` 太小，上游大响应头（大 Cookie）会导致 502；
- WebSocket：`Upgrade/Connection` 逐跳头，必须转发；`proxy_read_timeout` 大于心跳周期。

---

## 8.6 缓存与压缩

- HTTP 缓存：`no-cache` 用前验证；`immutable` 配内容哈希；`s-maxage` 只对共享缓存；`Vary` 影响缓存键；
- `proxy_cache_key` 默认 `$scheme$proxy_host$request_uri`；多域名需显式 `$host`；
- `proxy_cache_valid` 仅在响应无显式缓存头时起主要作用；带 `Set-Cookie`/`Vary: *` 不缓存；
- `proxy_cache_lock on` 防击穿；`proxy_cache_background_update` + `use_stale updating` 后台刷新；
- 开源版无内置 purge，用版本化 URL/短 TTL；
- gzip：默认只压 `text/html`；需 `gzip_types` + `gzip_vary on`；流式/已压缩内容不要压；HTTPS 含秘密+可控内容注意 BREACH。

---

## 8.7 限流与安全头

```nginx
limit_req_zone $binary_remote_addr zone=req_ip:10m rate=10r/s;
limit_conn_zone $binary_remote_addr zone=conn_ip:10m;

server {
    limit_req zone=req_ip burst=20 nodelay;
    limit_req_status 429;
    limit_conn conn_ip 20;
    limit_conn_status 429;
}
```

- 漏桶：超过 rate 延迟/拒绝；`nodelay` 立即处理突发；`delay=N`；
- 共享内存按实例；多实例总限额 ≈ 实例数 × 单实例限额；全局限流需外部令牌桶；
- 在 LB 后面，`$binary_remote_addr` 是 LB IP，需可信 `real_ip`/PROXY protocol；
- `limit_req_dry_run on` 可先观察；
- 429 更符合语义，配 `Retry-After`。

安全头：

```nginx
add_header Strict-Transport-Security "max-age=300" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'" always;
```

- `add_header` 默认只对 2xx/3xx 生效，4xx/5xx 需 `always`；
- CORS：精确 Origin 白名单；带 credentials 不能 `*`；`Vary: Origin`；Nginx 与上游别重复设置；
- `proxy_hide_header` 去重。

---

## 8.8 XFF 信任边界与请求体限制

- 客户端传入的 `X-Forwarded-For` 不可信；只有可信代理追加部分才可信；
- `set_real_ip_from` 指定可信代理；`real_ip_recursive on` 从右往左跳过可信；
- 边界统一覆盖 `X-Forwarded-For $remote_addr`；
- 不信任 `Host` / `X-Forwarded-Host/Proto` 生成敏感链接；
- `client_max_body_size` 默认 1m，超出 413；按路由设置；
- 请求走私根因是链路 CL/TE 解析不一致：保持补丁、统一栈、禁止绕过代理直连。

---

## 8.9 TLS、SNI、HTTP/2/3

- 证书文件顺序：叶子在前、中间证书在后；用 `openssl s_client -showcerts` 和外部探针校验；
- SNI 在 ClientHello 里，Host 头在后；未知 SNI 落 `default_server` 或 `ssl_reject_handshake on`；
- 默认 `ssl_protocols TLSv1.2 TLSv1.3`；会话缓存/ticket 多实例要共享 key；
- 上游 HTTPS 默认不验证：`proxy_ssl_verify off`；生产要 `on` + `proxy_ssl_trusted_certificate` + `proxy_ssl_server_name on`；
- HSTS 先短 max-age，再考虑 includeSubDomains/preload；
- Nginx 1.25.1+ `http2 on;`；HTTP/3 实验性且默认不编译，需 UDP 443 + Alt-Svc；
- OCSP stapling 并非所有 CA 支持（Let's Encrypt 2025 已停止 OCSP）。

---

## 8.10 Linux 网络排障

```bash
ss -s; ss -lntp; ss -tan state time-wait
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' https://example.com/
dig example.com +stats
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
tcpdump -ni any -c 50 'tcp port 443'
```

- `TIME_WAIT` 多通常是主动关闭短连接；先启用 upstream keepalive，不要乱改内核；
- `CLOSE_WAIT` 多通常是应用没 close；
- `SYN_RECV` 激增可能是 backlog/accept 慢/SYN 攻击；
- `backlog` 受 `net.core.somaxconn` 截断；Nginx listen 默认 511；
- 连接超时 vs 连接拒绝指向不同问题。

---

## 8.11 深入阅读

- [Nginx Docs](https://nginx.org/en/docs/)｜[Beginner's Guide](https://nginx.org/en/docs/beginners_guide.html)｜[Controlling nginx](https://nginx.org/en/docs/control.html)｜[HTTP Core](https://nginx.org/en/docs/http/ngx_http_core_module.html)
- [Proxy Module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)｜[Upstream](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)｜[WebSocket](https://nginx.org/en/docs/http/websocket.html)｜[Limit Req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html)｜[SSL](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)
- [MDN Caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)｜[MDN CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)｜[RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html)｜[RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.html)｜[RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html)
- [MDN X-Forwarded-For](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For)｜[RFC 9112 §11.2](https://www.rfc-editor.org/rfc/rfc9112.html)｜[OWASP Headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html)｜[PortSwigger Request Smuggling](https://portswigger.net/web-security/request-smuggling)
- [Envoy](https://www.envoyproxy.io/docs/envoy/latest/intro/what_is_envoy)｜[Azure API Gateway](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/gateway)｜[Sam Newman BFF](https://samnewman.io/patterns/architectural/bff/)

---

## 8.12 发散思考

1. 为什么 SSE 会被 Nginx 攒批？`proxy_buffering off` 和 `X-Accel-Buffering: no` 哪个更好？
2. `proxy_read_timeout` 是总时长吗？流式/WebSocket 怎么设？
3. `limit_req` 在多实例下为什么失效？LB 后面怎么拿到真实 IP？
4. 为什么 `proxy_pass` 的尾斜杠会导致 404？如何避免？
5. `add_header` 为什么有时不生效？`always` 和继承规则怎么坑人？
6. Nginx 和上游同时加 CORS 头会怎样？怎么排查重复头？
7. `X-Forwarded-For` 伪造会造成哪些安全/限流问题？
8. 证书链错误为什么浏览器正常 curl 不正常？如何验证？
9. Nginx 和 Envoy/API Gateway/BFF 怎么分工？什么时候需要下一层？

---

## 本章小结

- 理解 location/proxy_pass、继承规则、upstream/重试；
- 超时分层、缓冲/SSE/WS、缓存/压缩、限流、TLS/SNI、安全头；
- 只信任可信代理的 XFF；请求体/头限制；
- 会用 `ss`/`curl -w`/`dig`/`openssl s_client`/`tcpdump` 分层排障。
