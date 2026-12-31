# 第 2 章 API 演进、幂等与契约

> 模块：08-后端与系统设计  
> 预计时间：3 小时  
> 配套 demo：[demo/idempotency_outbox_demo.py](demo/idempotency_outbox_demo.py)

---

## 2.1 线上问题卡片

- 用户点「提交订单」，网络超时后重试，结果创建了 2 个订单；
- 后端把 `amount` 字段改成 `total_amount`，旧版 App 直接崩溃；
- 客户端和服务端对「成功/失败」理解不一致，重复扣款；
- 文档更新了，代码没更新，联调时才发现。

**API 一旦发布，就会有人依赖；演进和幂等比「设计新接口」更难。**

---

## 2.2 版本化与兼容

- 路径版本 `/v1/` 或 Header 版本；
- 兼容变更：新增可选字段、放宽校验、新增枚举值（客户端需容忍未知值）；
- 破坏变更：删字段、改类型、改语义、收紧校验 → 新版本或扩展-收缩；
- 数据库/API 迁移用 **expand-contract**：先加新、双写/双读、切流、最后删旧。

---

## 2.3 幂等键（Idempotency-Key）

用于让 POST/PATCH 等非幂等操作在重试下安全：

1. 客户端生成唯一 key（UUID），重试复用同一 key；
2. 服务端保存 `(user_id, key)` → 请求指纹、状态、响应；
3. 缺 key → 400；同 key 不同参数（指纹不同）→ 422/409；
4. 请求进行中重复 → 409；已完成 → 返回原响应；
5. 业务副作用与幂等记录在同一数据库事务。

表结构：

```sql
CREATE TABLE idempotency_keys (
  user_id TEXT NOT NULL,
  key TEXT NOT NULL,
  fingerprint TEXT NOT NULL,
  status TEXT NOT NULL,         -- in_progress | completed
  response_code INTEGER,
  response_body TEXT,
  created_at TIMESTAMP,
  PRIMARY KEY (user_id, key)
);
```

> 参考 IETF `draft-ietf-httpapi-idempotency-key-header`（仍为草案）与 Stripe 实现；不要把 `Idempotency-Key` 只放在内存里。

---

## 2.4 契约测试

- OpenAPI 校验：请求/响应 schema、状态码；
- Consumer-driven contract（Pact 等）：消费者定义期望，提供者验证；
- Schemathesis：基于 OpenAPI 生成测试请求；
- CI 检查：schema 破坏性变更、未实现字段、错误模型不一致。

---

## 2.5 动手实验

运行 `python3 demo/idempotency_outbox_demo.py`：

1. 同 `request_id` 发 10 次，只创建 1 个订单；
2. 同 key 改金额，返回冲突；
3. 模拟 DB 提交后、发消息前崩溃：先丢失事件，再用 outbox 恢复；
4. 消费者重复投递：用 `processed_messages` 去重，副作用只执行一次。

---

## 2.6 深入阅读

- [RFC 9110: Idempotent methods](https://www.rfc-editor.org/rfc/rfc9110.html#name-idempotent-methods)｜[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)｜[OpenAPI 3.2.1](https://spec.openapis.org/oas/latest.html)
- [IETF Idempotency-Key draft](https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-09.txt)｜[Stripe Idempotent Requests](https://docs.stripe.com/api/idempotent_requests)
- [Pact](https://docs.pact.io/)｜[Schemathesis](https://schemathesis.readthedocs.io/en/stable/)｜[Martin Fowler: ParallelChange](https://martinfowler.com/bliki/ParallelChange.html)

---

## 2.7 发散思考

1. 幂等键谁生成？客户端超时后重试同一个 key，服务端如何识别？
2. 同 key 不同参数返回 409 还是 422？为什么不能返回原结果？
3. 幂等记录保留多久？过期后重试会怎样？
4. 幂等和分布式锁的关系是什么？能用锁代替幂等吗？
5. API 字段改名怎么做到零停机？旧客户端怎么迁移？
6. 契约测试和集成测试的边界在哪？你会在 CI 里卡哪一层？

---

## 本章小结

- API 演进优先兼容变更 + expand-contract；
- 幂等键 = 唯一键 + 指纹 + 状态 + 结果，和业务副作用同事务；
- 契约测试让文档/代码/客户端保持一致。
