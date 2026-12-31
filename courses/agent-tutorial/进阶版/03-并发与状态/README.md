# 03 并发、状态与可恢复流

> 对应项目版本：**V2 并发与状态**  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`lib/store.py`、`lib/streams.py`、`lib/queue.py`）  
> 目标：从「能跑」到「并发和故障下仍然正确」。

## 学完能做什么

- 设计会话/消息/工具调用/用量账本的持久化模型，并保证租户边界；
- 说清楚什么时候不该用锁，能实现 DB 条件更新、乐观锁、Redis 租约 + fencing token；
- 用幂等键、唯一约束、outbox、对账处理重复与部分失败；
- 设计有界队列、ack/心跳、DLQ、优雅停机与 stale 任务回收；
- 实现可重连的 SSE 流，处理慢消费者与断线续传。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [持久化会话与事件日志](01-持久化会话与事件日志.md) | Postgres 表设计（tenant/session/run/message/tool_call/usage）、事件日志 vs 快照、索引、迁移、租户边界 | 内存会话迁 Postgres；验证查询走索引且带租户条件 |
| 2 | [锁竞争与分布式协调](02-锁竞争与分布式协调.md) | 什么时候不该用锁；DB 行锁/条件更新/乐观锁；Redis 租约 + fencing；Redlock 争议；etcd 租约；幂等；单写者 | 同会话双请求复现消息交错；锁过期旧持有者写入被 fencing 拒绝；对比 DB CAS 与 Redis 锁 |
| 3 | [队列、背压与可恢复流](03-队列背压与可恢复流.md) | 有界队列、ack/心跳、DLQ、stale reconciler、优雅停机；SSE `Last-Event-ID`、Redis Streams 续流、慢消费者、断连是否取消 | 队列积压 + Worker 崩溃重投；SSE 断线重连不丢/不重 token |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 并发扣费竞态 | [demo/quota_race.py](demo/quota_race.py) | 复现 check-then-act 超扣，对比条件更新与幂等键修复 |
| 限流算法对比 | [demo/rate_limit_algorithms.py](demo/rate_limit_algorithms.py) | 固定窗口 / 令牌桶 / GCRA 的突发与平滑差异 |
| Redis Lua 参考 | [demo/redis_rate_limit.lua](demo/redis_rate_limit.lua) | 分布式令牌桶 Lua 脚本（需 Redis 才可运行） |
| Demo 说明 | [demo/README.md](demo/README.md) | 运行命令与实验解读 |

快速开始（纯标准库）：

```bash
cd 进阶版/03-并发与状态/demo
python3 quota_race.py
python3 rate_limit_algorithms.py
```

## 原始项目 / 参考地址

- **Redis 分布式锁**：<https://redis.io/docs/latest/develop/use/patterns/distributed-locks/>
- **Redis Lua/EVAL**：<https://redis.io/docs/latest/develop/programmability/eval-intro/>
- **Redlock 争论**：Martin Kleppmann <https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html>；antirez <http://antirez.com/news/101>
- **etcd lease/txn**：<https://etcd.io/docs/v3.5/learning/api/>
- **Postgres 显式锁**：<https://www.postgresql.org/docs/current/explicit-locking.html>
- **Stripe 幂等键**：<https://docs.stripe.com/api/idempotent_requests>
- **Transactional Outbox**：<https://microservices.io/patterns/data/transactional-outbox.html>
- **Saga**：<https://microservices.io/patterns/data/saga.html>
- **Redis Streams**：<https://redis.io/docs/latest/develop/data-types/streams/>
- **NATS JetStream**：<https://docs.nats.io/concepts/jetstream>
- **RabbitMQ Quorum Queues**：<https://www.rabbitmq.com/docs/quorum-queues>
- **AI SDK Resumable Streams**：<https://ai-sdk.dev/docs/ai-sdk-ui/chatbot-resume-streams>
- **vercel/resumable-stream**：<https://github.com/vercel/resumable-stream>
- **MVCC/事务经典**：[Designing Data-Intensive Applications](https://dataintensive.net/)

### 平台源码对照

- **Dify**：`api/core/app/apps/streaming_utils.py`、`api/libs/broadcast_channel/redis/streams_channel.py`、`api/core/app/features/rate_limiting/rate_limit.py`
- **FastGPT**：`.agents/design/core/workflow/bullmq-workflow-scheduling.md`、`quotaLock.ts`、`streamResume.ts`
- **RAGFlow**：`internal/engine/nats/nats.go`、`internal/ingestion/service/ingestion_service.go`、`internal/dao/ingestion_task.go`
- **MaxKB**：`apps/application/workflow/message_queue.py`、`apps/system_manage/models/chat_user_token_quota.py`（配额预检查/消费分离的竞态反例）

## 发散思考

1. 为什么很多问题「加一把分布式锁」反而更糟？请举出你系统里三个不该用锁的场景。
2. 如果 Redis 锁过期而旧持有者还在写数据库，fencing token 应该由谁校验？放在哪一层？
3. 余额 100，100 个并发请求各扣 1：用数据库、Redis、队列分别怎么实现不超卖？各自代价？
4. 同一会话的用户连发两条消息，你会选择排队、拒绝、合并还是中断上一条？不同选择的用户体验和一致性影响是什么？
5. 幂等键应该由谁生成、存在哪里、保留多久？客户端超时后重试同一个键，服务端怎么知道是同一个请求？
6. 队列积压 10 万条时，你会丢弃新任务、丢弃旧任务、限流还是扩容？怎么保证核心租户不被饿死？
7. SSE 断线时，后端任务应该继续还是取消？如何区分「用户离开」和「网络抖动」？
8. 如果 Worker 在写数据库之后、ack 队列之前崩溃，会发生什么？如何设计成「至少一次 + 幂等」？
9. 如果事件日志无限增长，你会用快照、压缩还是 TTL？怎么保证恢复时状态正确？

## 完成标准

- 能复现并解释 lost update、超卖、重复副作用、锁过期覆盖、SSE 丢事件；
- 能写出并发正确性测试，不靠「人工看日志」证明；
- 能说清自己的方案在 Redis/DB/Worker 崩溃时是「丢失」「重复」还是「恰好一次效果」。
