# 08 后端与系统设计

> 面向会基础 FastAPI/HTTP/数据库的开发者。  
> 目标：补上通用后端架构能力——API 契约、认证授权、缓存与一致性、系统设计方法、经典案例与容量估算。与 AI 模块交叉引用，不重复 LLM 网关/限流/锁的细节。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [API 设计与协议选择](01-API设计与协议选择.md) | REST 资源设计、GraphQL/gRPC 取舍、OpenAPI 3.2、RFC 9457 错误模型、游标分页 | 同一订单查询用 REST/GraphQL 思路对比；写 OpenAPI 契约 |
| 2 | [API 演进、幂等与契约](02-API演进幂等与契约.md) | 版本化、Idempotency-Key、请求指纹、契约测试、兼容性 | 用 SQLite 实现幂等下单：同 key 10 次仅 1 单；不同 payload 拒绝 |
| 3 | [HTTP 缓存与实时通道](03-HTTP缓存与实时通道.md) | 缓存头/ETag/304、CORS、HTTP/1.1→2→3、SSE vs WebSocket | 给接口加 ETag + 304；写 SSE/WS 选型报告 |
| 4 | [认证授权与 Web 安全](04-认证授权与Web安全.md) | Session vs JWT、OAuth2 授权码+PKCE、OIDC、RBAC/ABAC、CSRF/XSS/SSRF、OWASP Top 10:2025 | Session + CSRF demo；RBAC/ABAC 越权测试矩阵 |
| 5 | [缓存、消息与一致性](05-缓存消息与一致性.md) | Cache-Aside、击穿/雪崩/穿透、singleflight、outbox、Saga、幂等消费者 | 复现写后脏缓存；outbox + 重复投递实验 |
| 6 | [系统设计方法与容量估算](06-系统设计方法与容量估算.md) | 需求/约束、Little's Law、容量公式、CAP/PACELC、失败矩阵、单体/服务拆分、网关/BFF | 100 万 DAU 容量估算表；写服务拆分 ADR |
| 7 | [经典系统设计案例与多租户 SaaS](07-经典系统设计案例与多租户SaaS.md) | 短链、Feed、IM、通知、限流器、文件上传、订单支付、SaaS、搜索、API 网关/BFF | 选 2 个做 MVP，其余做 45 分钟设计评审 |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 幂等 + Outbox + 幂等消费者 | [demo/idempotency_outbox_demo.py](demo/idempotency_outbox_demo.py) | SQLite 复现重复请求、事件丢失、重复消费，然后修复 |
| 容量估算 | [demo/capacity_calc.py](demo/capacity_calc.py) | 按 DAU/延迟/存储/成本算 QPS、在途、存储、副本 |
| HTTP 缓存/CORS/CSP/CSRF | [../07-前端工程进阶/demo/security_demo.py](../07-前端工程进阶/demo/security_demo.py) | 同时覆盖前后端安全边界 |

## 深入阅读

- **API/HTTP**：[RFC 9110 HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)｜[RFC 9111 Caching](https://www.rfc-editor.org/rfc/rfc9111.html)｜[RFC 9112](https://www.rfc-editor.org/rfc/rfc9112.html)｜[RFC 9113 HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html)｜[RFC 9114 HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html)｜[RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457.html)｜[OpenAPI 3.2.1](https://spec.openapis.org/oas/latest.html)
- **认证安全**：[RFC 6749 OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html)｜[RFC 7636 PKCE](https://www.rfc-editor.org/rfc/rfc7636.html)｜[RFC 9700 OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html)｜[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html)｜[OWASP Top 10:2025](https://owasp.org/Top10/2025/)｜[OWASP Cheat Sheets](https://cheatsheetseries.owasp.org/)
- **架构/模式**：[Azure Cloud Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)｜[AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)｜[Google SRE NALSD](https://sre.google/workbook/non-abstract-design/)｜[DDIA](https://dataintensive.net/)｜[System Design Primer](https://github.com/donnemartin/system-design-primer)｜[Martin Fowler](https://martinfowler.com/)
- **缓存/消息**：[Redis Patterns](https://redis.io/docs/latest/develop/clients/patterns/)｜[Cache-Aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)｜[Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)｜[Saga](https://microservices.io/patterns/data/saga.html)｜[Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html)
- **案例**：[Stripe Rate Limiters](https://stripe.com/blog/rate-limiters)｜[Stripe Idempotent Requests](https://docs.stripe.com/api/idempotent_requests)｜[Stripe Webhooks](https://docs.stripe.com/webhooks)｜[S3 Presigned URL](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)｜[AWS SaaS Lens](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/saas-lens.html)

## 发散思考

1. 同一个「订单查询」用 REST、GraphQL、gRPC 分别怎么设计？移动端/后端内部/第三方开放 API 会选哪个？
2. 幂等键由谁生成、存在哪、过期多久？同 key 不同参数该返回 400/409/422？为什么？
3. 缓存「先更新 DB 再删缓存」为什么仍可能脏读？延迟双删能保证一致吗？
4. 什么时候单体比微服务更好？出现什么信号才值得拆服务？
5. CORS 不是授权、SameSite 不是 CSRF 的唯一解、WAF 不是输入校验——这些边界如何落到设计评审？
6. 系统设计里「写扩散 vs 读扩散」「强一致 vs 最终一致」「同步 vs 异步」怎么用数字算，而不是靠感觉？
7. 多租户 SaaS 的隔离应该做到哪种程度：共享表 + tenant_id、schema 隔离、独立库？分别的爆炸半径/成本是什么？
8. 如果只能保留一个 SLO，前端/后端/产品分别会选什么？为什么它们会冲突？
9. 你所在团队最常被忽略的非功能需求是什么？补成可测场景并设计实验。

## 完成标准

- 能写出清晰的 API 契约、错误模型和分页方案；
- 能实现幂等、outbox、幂等消费者，并解释为什么「至少一次 + 幂等」是现实选择；
- 能用容量估算、失败矩阵和 ADR 做系统设计取舍；
- 能拿经典案例做 45 分钟架构评审并回应质疑。
