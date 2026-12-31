# 第 5 章 Web 安全与网络

> 模块：07-前端工程进阶  
> 预计时间：2.5 小时  
> 配套 demo：[demo/security_demo.py](demo/security_demo.py)

---

## 5.1 线上问题卡片

- 前端把 token 存 `localStorage`，被 XSS 一把偷走；
- 接口返回 `Access-Control-Allow-Origin: *` 且带 credentials，配置直接失效；
- 以为 CORS 配好就安全，结果表单 POST 照样触发 CSRF；
- CSP 里加了 `'unsafe-inline'`，等于没加。

**安全是浏览器、Cookie、CORS、CSP、后端校验共同作用的边界。**

---

## 5.2 同源策略、CORS

- **同源**：协议 + 主机 + 端口都相同；
- **SOP**：限制跨源脚本读取响应，但**不阻止请求被发送**；
- **CORS**：服务器告诉浏览器哪些其他源可以读取响应；
- 预检：非简单请求（JSON POST、自定义头）先发 `OPTIONS`，带 `Origin`、`Access-Control-Request-Method/Headers`；
- 带凭证（Cookie/HTTP Auth）时 `Access-Control-Allow-Origin` 必须是具体来源，不能用 `*`，并返回 `Access-Control-Allow-Credentials: true`；
- 响应依赖 Origin 时加 `Vary: Origin`。

> CORS 不是认证、不是授权、也不能单独防 CSRF。

---

## 5.3 Cookie 与 CSRF

Cookie 属性：

| 属性 | 作用 |
| --- | --- |
| `HttpOnly` | JS 读不到（`document.cookie` 不可见），降低 XSS 窃取；仍会随请求发送 |
| `Secure` | 仅 HTTPS 发送 |
| `SameSite=Strict` | 任何跨站请求都不发 |
| `SameSite=Lax` | 跨站顶级导航的安全方法（如点击链接 GET）发送；跨站 fetch/iframe/POST 不发 |
| `SameSite=None` | 跨站也发，必须 `Secure` |

CSRF 防御层次：

1. 同步 CSRF token（服务端生成、绑定会话、不可预测）；
2. 检查 `Sec-Fetch-Site` / `Origin`；
3. 状态变更请求用非简单请求（JSON + 自定义头）；
4. `SameSite` 作为纵深防御；
5. 状态变更不要用 GET。

注意：SameSite 基于站点（scheme + registrable domain），**端口不同不一定跨站**；`localhost` 和 `127.0.0.1` 是不同 host。

---

## 5.4 XSS 与 CSP

XSS 防护优先级：

1. 输出编码/安全 DOM API：文本用 `textContent`，不要拼 `innerHTML`；
2. 富文本用维护中的净化库（如 DOMPurify），白名单标签/属性；
3. 框架自动转义，`dangerouslySetInnerHTML` / `v-html` 只用于可信/已净化内容；
4. CSP 是纵深防御，不是替代品。

CSP 示例：

```
Content-Security-Policy: default-src 'self';
  script-src 'self' 'nonce-<每响应随机值>';
  style-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
```

- 使用 nonce 时不要再加 `'unsafe-inline'`；
- 带 nonce 的页面应 `Cache-Control: private`，避免共享缓存复用 nonce；
- 上线先 `Report-Only` 收集违规，再收紧。

---

## 5.5 安全响应头

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), camera=(), microphone=()
```

HSTS 先在短 `max-age` 灰度，再考虑 `preload`（影响所有子域且移除周期长）。

---

## 5.6 动手实验

运行 `python3 demo/security_demo.py`，打开 `http://127.0.0.1:8000/`：

1. `immutable`：第二次请求命中缓存；`no-cache+ETag`：Network 显示 304（fetch 可能看到 200，以 Network 为准）；`no-store`：每次 `time` 都变；
2. CORS 允许：先 OPTIONS 204 再 POST 200，响应含 `Access-Control-Allow-*`、`Vary: Origin`、`cookieSeen: true`；
3. CORS 拒绝：Console 报 CORS 错误，JS 只有 `TypeError`，真实 POST 不发；
4. CSP 按钮：无 nonce 的内联脚本被拦截并触发 `securitypolicyviolation`；
5. 带 CSRF token 的 POST 返回 200，不带返回 403；
6. `document.cookie` 读不到 HttpOnly 会话 Cookie，但服务端能收到。

实验只用于本地防御性演示，不提供攻击载荷。

---

## 5.7 深入阅读

- [MDN: CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)｜[MDN: CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy)｜[MDN: Cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)｜[MDN: CSRF](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF)｜[MDN: XSS](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/XSS)
- [OWASP XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)｜[CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)｜[CORS Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/CORS_Security_Cheat_Sheet.html)｜[HTTP Headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html)
- [DOMPurify](https://github.com/cure53/DOMPurify)｜[Fetch Standard (CORS)](https://fetch.spec.whatwg.org/)

---

## 5.8 发散思考

1. 为什么 CORS 不能防 CSRF？表单 POST 为什么不触发预检？
2. JWT 放 `Authorization` 头和放 Cookie 的问题分别是什么？
3. `SameSite=Lax` 能覆盖所有 CSRF 吗？哪些场景仍会漏？
4. `HttpOnly` 能阻止 XSS 发请求吗？为什么还要 CSRF token？
5. CSP 为什么不能替代输出编码？先 Report-Only 的意义是什么？
6. 如果你发现生产 `Access-Control-Allow-Origin: *` 且允许 credentials，修复顺序是什么？
7. 前端如何参与「最小权限」？哪些数据不该下发到浏览器？

---

## 本章小结

- SOP 限制读取，不阻止发送；CORS 是浏览器放宽读取的机制；
- Cookie 属性 + CSRF token + Origin 校验 + SameSite 多层防御；
- XSS 首要靠输出编码/净化，CSP 是纵深防御；
- 安全头/HTTPS/HSTS 先灰度，再收紧。

下一章：[第 6 章 工程化、测试与可访问性](06-工程化测试与可访问性.md)
