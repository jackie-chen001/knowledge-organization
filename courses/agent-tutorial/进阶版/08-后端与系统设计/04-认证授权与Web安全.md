# 第 4 章 认证授权与 Web 安全

> 模块：08-后端与系统设计  
> 预计时间：3 小时  
> 相关 demo：[../07-前端工程进阶/demo/security_demo.py](../07-前端工程进阶/demo/security_demo.py)

---

## 4.1 线上问题卡片

- 用 JWT 做「无状态会话」，结果无法注销、权限变更延迟；
- 把 token 放 `localStorage`，XSS 后全泄露；
- OAuth 回调没校验 `state`，登录 CSRF；
- 改了 URL 里的 `invoiceId` 就能看到别人的发票（IDOR）；
- 用户输入拼进 SQL/命令，或者服务端请求任意 URL（SSRF）。

**认证（你是谁）、授权（你能做什么）、会话、浏览器安全是四件事。**

---

## 4.2 Session vs JWT

| 维度 | 服务端 Session | 无状态 JWT |
| --- | --- | --- |
| 状态 | 服务端存 session，Cookie 放随机 SID | 声明在 token，服务端验签 |
| 撤销 | 删 session 即失效 | 短 TTL + 黑名单/版本号/refresh 轮换 |
| CSRF | Cookie 自动带，需 CSRF 防护 | Authorization 头不自动带；放 Cookie 仍需防护 |
| 适合 | SSR/后台/BFF | 短期 API token、移动端、服务间 |

OWASP 不推荐把 JWT 当会话管理的万能方案；token 不要放 `localStorage`/`sessionStorage`（一次 XSS 全泄露），优先 `HttpOnly; Secure; SameSite` Cookie 或 BFF。

JWT 校验：算法白名单（拒 `none`）；通过可信 issuer 的 JWKS 按 `kid` 取公钥；不信任 token 头里的 `jku/jwk`；验签后校验 `iss/aud/exp/nbf`；授权仍在服务端做。

---

## 4.3 OAuth 2.0 与 OIDC

授权码流程（RFC 6749）：

1. 浏览器跳转授权端点，带 `client_id/scope/state/redirect_uri/code_challenge`；
2. 用户同意后回调 `code`；
3. 后端用 `code + code_verifier` 到 token 端点换 token；
4. `redirect_uri` 必须精确匹配，`code` 一次性。

PKCE（RFC 7636）：`code_challenge = BASE64URL(SHA256(code_verifier))`；公共客户端必须用 PKCE，机密客户端推荐（RFC 9700）。

OIDC：在 OAuth2 上加身份层，返回 ID Token（JWT），含 `iss/sub/aud/exp`；`nonce` 防重放；用 issuer JWKS 验签；`sub` 映射本地用户。

---

## 4.4 授权：RBAC / ABAC / 资源级

- **RBAC**：角色 → 权限；
- **ABAC**：属性（用户/资源/环境）策略，如「仅本部门 + 工作时间 + 金额 < 1 万」；
- **资源级授权**：每个对象都要校验归属（`WHERE id=? AND tenant_id=?`），UUID 不能代替授权；
- 防批量赋值：禁止客户端直接改 `role/tenant_id`；
- 管理员路由独立保护。

---

## 4.5 OWASP Top 10:2025 与防御

| 风险 | 典型防护 |
| --- | --- |
| A01 Broken Access Control（含 SSRF/CSRF/IDOR） | 默认拒绝、对象级授权、SSRF allowlist、CSRF token |
| A02 Security Misconfiguration | 安全头、关闭调试、最小权限、CORS 精确白名单 |
| A03 Software Supply Chain | lockfile、SBOM、扫描、固定 commit SHA |
| A05 Injection（含 XSS/SQLi） | 参数化查询、输出编码、白名单 |
| A07 Authentication Failures | Argon2id/bcrypt、MFA、统一错误、限流 |
| A10 Mishandling of Exceptional Conditions | 异常默认拒绝、不泄露内部信息、fail-closed |

**XSS**：输出编码/净化为主，CSP 为纵深防御。
**CSRF**：token + Origin/`Sec-Fetch-Site` + 非简单请求 + SameSite。
**SSRF**：协议 allowlist、域名 allowlist、DNS 解析后拒绝私网/回环/元数据 IP、禁止重定向、固定 IP。

---

## 4.6 动手实验

1. 运行 `security_demo.py`：CORS 预检、CSP 拦截、CSRF token、HttpOnly 验证；
2. 设计一个 Session + CSRF 登录态，再写「短期 access token + 刷新」方案，对比撤销/CSRF/XSS；
3. 用 SQLite 写一个 IDOR 测试：用户 A 读/改用户 B 的订单，必须 404/403；
4. 写一个 SSRF allowlist 小服务：只允许 localhost 某个 mock 端口，验证其他目标、重定向被拒；
5. 对照 OWASP Top 10:2025 给你现有项目做一次威胁建模。

---

## 4.7 深入阅读

- [RFC 6749 OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html)｜[RFC 7636 PKCE](https://www.rfc-editor.org/rfc/rfc7636.html)｜[RFC 9700 OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)｜[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)｜[RFC 7519 JWT](https://www.rfc-editor.org/rfc/rfc7519.html)
- [OWASP Top 10:2025](https://owasp.org/Top10/2025/)｜[OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)｜[OWASP Session](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)｜[JWT](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)
- [MDN CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)｜[MDN CSRF](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/CSRF)｜[MDN XSS](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks/XSS)

---

## 4.8 发散思考

1. 后台管理、移动端、第三方开放 API，分别选 Session/JWT/OAuth2 哪种？为什么？
2. 短 TTL JWT 能解决撤销吗？和 session 比代价是什么？
3. OAuth 授权码为什么必须精确匹配 `redirect_uri`？PKCE 防什么？
4. RBAC 和 ABAC 怎么组合？什么时候需要策略引擎？
5. IDOR 靠「UUID 猜不到」安全吗？为什么必须做对象级授权？
6. 如果用户输入被拼进 SQL/命令，参数化之外还需要哪些层？
7. SSRF 的 allowlist 怎么防 DNS rebinding 和重定向？
8. 你项目中最可能出现在 OWASP Top 10 哪一项？怎么验证？

---

## 本章小结

- 认证/授权/会话分层：Session vs JWT、OAuth2/OIDC、RBAC/ABAC；
- 浏览器侧：Cookie 属性、CSRF、XSS、CSP、CORS 边界；
- OWASP Top 10:2025 是检查表，不是一次性考试；
- 安全必须用测试（IDOR/SSRF/CSRF）验证。
