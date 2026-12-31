# 第 1 章 API 设计与协议选择

> 模块：08-后端与系统设计  
> 预计时间：2.5 小时

---

## 1.1 线上问题卡片

一个 App 首页要展示「订单 + 用户 + 物流状态」，前端调了 7 个接口：

- 有的返回全部字段，前端只用到 3 个；
- 有的错误返回 `{"msg": "error"}`，有的返回 HTTP 200 + `{"code": 500}`；
- 列表分页用 `OFFSET 100000`，越翻越慢；
- 文档在飞书，和代码已经不一致。

**API 不是「能返回 JSON 就行」，它是前后端之间最重要的契约。**

---

## 1.2 资源设计与 REST

- 资源用复数名词 + 稳定 ID：`/v1/orders/{orderId}`；
- `POST` 创建返回 `201` + `Location`；`PUT` 全量替换；`PATCH` 局部更新；`DELETE` 幂等；
- 动作型接口：`POST /v1/orders/{id}:cancel`；
- 状态码：200/201/204、400/401/403/404/409/412/422/429/5xx；
- 安全方法（GET/HEAD/OPTIONS）不应产生副作用；`PUT/DELETE` 幂等；`POST` 通常不幂等。

---

## 1.3 REST vs GraphQL vs gRPC

| 维度 | REST | GraphQL | gRPC |
| --- | --- | --- | --- |
| 适合 | 资源型 CRUD、公开 API、缓存友好 | 前端聚合、字段裁剪、多端 | 内部高吞吐 RPC、流式 |
| 契约 | OpenAPI | Schema | `.proto` |
| 缓存 | HTTP 缓存天然支持 | 需额外设计（GET vs POST/持久化查询） | 需自定义 |
| 流式 | SSE/WebSocket | Subscription（实现各异） | 双向流 |
| 成本 | 多次请求/过取 | 复杂查询、N+1、深度/成本限制 | 调试/浏览器支持较弱 |

不要为了「看起来现代」上 GraphQL：复杂查询、缓存、鉴权、成本控制都要额外设计。

---

## 1.4 错误模型：RFC 9457

```http
HTTP/1.1 409 Conflict
Content-Type: application/problem+json

{
  "type": "https://api.example.com/problems/order-already-paid",
  "title": "Order already paid",
  "status": 409,
  "detail": "Order ord_123 was paid and cannot be cancelled.",
  "instance": "/v1/orders/ord_123/cancel",
  "code": "ORDER_ALREADY_PAID",
  "trace_id": "01JGF..."
}
```

- HTTP 状态码表达通用语义；业务错误用稳定 `type`/`code`；
- 不返回堆栈/SQL；带 `trace_id` 方便排障；
- 客户端只依赖稳定字段。

---

## 1.5 分页

| 方式 | 优点 | 代价 |
| --- | --- | --- |
| OFFSET/LIMIT | 简单、可跳页 | 深翻慢；并发写入会重复/漏 |
| Cursor/键集 | 稳定、高效 | 不能随机跳页 |

```sql
-- 索引 (created_at DESC, id DESC)
SELECT * FROM orders
WHERE status = 'paid' AND (created_at, id) < ($1, $2)
ORDER BY created_at DESC, id DESC LIMIT $3;
```

`page_size` 服务端设上限；`page_token` 不透明、签名；翻页参数需一致。

---

## 1.6 OpenAPI 契约

OpenAPI 3.2 描述路径、模型、错误；能生成 mock、校验、SDK、契约测试；把 RFC 9457 `Problem` 放进 `components`；CI 检查 breaking change。

```yaml
openapi: 3.2.1
info: { title: Order API, version: 1.0.0 }
paths:
  /v1/orders/{orderId}:
    get:
      responses:
        "200":
          description: Order
          content:
            application/json:
              schema: { $ref: "#/components/schemas/Order" }
        "404":
          description: Not found
          content:
            application/problem+json:
              schema: { $ref: "#/components/schemas/Problem" }
```

---

## 1.7 动手实验

1. 给「订单查询」设计 REST 接口：URL、方法、状态码、错误模型、分页；
2. 用 GraphQL 思路写出同一页面需要的数据，对比请求次数/载荷；
3. 写 OpenAPI 片段（路径 + 成功/错误 schema），用工具校验；
4. 对 10 万行数据对比 `OFFSET` 与 cursor 分页的执行计划/耗时（可用 SQLite）。

**深入阅读**：[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)｜[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)｜[OpenAPI 3.2.1](https://spec.openapis.org/oas/latest.html)｜[Google AIP-158 Pagination](https://google.aip.dev/158)｜[Stripe Pagination](https://docs.stripe.com/api/pagination)｜[GraphQL Learn](https://graphql.org/learn/)｜[gRPC Intro](https://grpc.io/docs/what-is-grpc/introduction/)

---

## 1.8 发散思考

1. 同一个需求，面向 App、第三方、内部服务分别会选 REST/GraphQL/gRPC 吗？为什么？
2. 为什么 `POST /orders/{id}:cancel` 比 `POST /orders/cancel?id=...` 更容易做权限与审计？
3. 错误返回 200 + code 和用 HTTP 状态码各有什么利弊？团队如何统一？
4. 游标分页为什么不能随机跳页？如果产品强要求页码怎么办？
5. GraphQL 的 N+1 和恶意深查询怎么防？
6. OpenAPI 由谁维护？代码生成和手写冲突时怎么决策？

---

## 本章小结

- REST 以资源为中心；GraphQL 适合聚合裁剪；gRPC 适合内部 RPC/流式；
- 错误模型用 RFC 9457；分页优先 cursor；
- 契约先行：OpenAPI + 契约测试 + breaking change 检查。
