# 第 6 章 消息队列：Kafka / RabbitMQ / NATS

> 模块：09-数据库与中间件  
> 预计时间：3.5 小时

---

## 6.1 线上问题卡片

- 消费者重启后重复消费，扣了两次款；
- 毒消息无限重投，把一个分区堵死；
- 发帖后才发消息，DB 提交成功但消息丢了（双写不一致）；
- 用 Kafka 做任务队列，消费者数超过分区数，一半闲着。

**消息系统先想语义、顺序、保留和失败，再选产品。**

---

## 6.2 通用原则

### 投递语义

- at-most-once：可能丢、不重；
- at-least-once：不丢、可能重 → 消费者必须幂等；
- exactly-once effect：生产去重 + 状态/位点原子提交 + 消费幂等，不是 broker 一个开关；
- Kafka 事务只覆盖 Kafka 内部，外部 DB/HTTP 副作用仍需幂等。

### 顺序

- 顺序是局部的：Kafka 分区内有序；RabbitMQ 单队列单消费者才有序；NATS 流/主题内顺序；
- 按业务键分区/路由；多消费者、重试、requeue、分区扩容会破坏顺序。

### Ack / Prefetch / 重试 / DLQ

- 处理成功再 ack；处理前 ack 变成 at-most-once；
- 有界在途（RabbitMQ prefetch、Kafka `max.poll.records`、NATS `MaxAckPending`）；
- 有限重试 + 指数退避 + jitter；永久错误快速 DLQ；
- DLQ 要有 owner、告警、保留、重放流程。

### 双写不一致

DB 提交成功但发消息失败 → 丢事件；先发消息后提交失败 → 幻影事件。用 **Transactional Outbox** + relay/CDC + 幂等消费。

---

## 6.3 Kafka 要点

- Topic 分分区；分区是追加日志 + offset；key 决定分区；
- consumer group 一个分区同一时刻只给一个消费者；组内消费者数 ≤ 分区数；
- Rebalance：成员/订阅变化/`max.poll.interval.ms` 超时触发；KIP-848 新协议 4.0 GA，但客户端默认仍 `classic`；
- 复制：ISR、`acks=all`（4.4 默认）、`min.insync.replicas`（默认 1，生产建议 ≥2）、`default.replication.factor`（默认 1，生产建议 ≥3）；
- Retention：`retention.ms/bytes` 按分区计算；log compaction 按 key 保留最新值（tombstone 删除）；
- 幂等 producer（默认开启）+ 事务 + `read_committed`；`transactional.id` 要稳定；
- 重试：无原生延迟队列，用 retry topic + `due_at` + DLT；
- 监控：分区级 lag、under-replicated、ISR 收缩、rebalance。

```bash
kafka-topics.sh --create --topic orders --partitions 3 --replication-factor 3
kafka-consumer-groups.sh --describe --group billing
```

---

## 6.4 RabbitMQ 要点

- Exchange：direct/topic/fanout/headers；无匹配 binding 消息丢弃（可用 alternate-exchange/mandatory）；
- Queue 类型：classic（默认非复制）、quorum（Raft 复制，默认 group size 3）、stream（追加日志，可回放，不支持 TTL/DLX/优先级）；
- 可靠投递：durable queue + persistent message + publisher confirms + 手动 ack + 持久化；
- quorum queue：默认 delivery limit 20（4.0）；4.3 起 `nack(requeue=true)` 不计 delivery count；死信默认 at-most-once，需 `dead-letter-strategy=at-least-once` + `overflow=reject-publish`；
- prefetch 按消费者生效；`0` 表示无限（危险）；global QoS 4.3 起默认禁用；
- DLX：拒绝、TTL 过期、max-length、delivery-limit；`x-death` 记录原因；
- AMQP 事务吞吐代价大，推荐 confirms + 幂等；
- 内存/磁盘水位告警会阻塞所有 publisher；队列设 max-length/overflow；
- 监控：ready/unacked、consumer 数、内存/磁盘告警、文件描述符。

---

## 6.5 NATS JetStream 要点

- Stream（`limits`/`interest`/`workqueue`）+ Consumer（cursor）；WorkQueue 第一个 ack 即删，consumer filter 不重叠；
- 默认 `MaxDeliver=-1`、`AckWait=30s`、`MaxAckPending=1000`；生产设有限 MaxDeliver + DLQ/term；
- Ack：ack/nak/term/in-progress；`backoff` 只作用于 AckWait 超时重投；
- 存储：file/memory；R=3 多数派 commit 后 PubAck；默认 `sync_interval` 批量 fsync，不等于立即落盘；
- 发布去重 `Nats-Msg-Id` 在 duplicate window（默认 2 分钟）内；
- KV 基于 Stream，支持 revision/CAS/watch/history/TTL；
- 适合轻量/低运维/多租户控制面；大生态连接器不如 Kafka。

---

## 6.6 选型矩阵

| 维度 | 队列形态（RabbitMQ quorum / NATS WorkQueue / Kafka share group） | 流形态（Kafka / RabbitMQ streams / NATS Limits） |
| --- | --- | --- |
| 消费 | 竞争消费者，任务分发 | 按位点/游标消费，可多独立读者、回放 |
| 保留 | ack 后删除（或重试/DLQ） | 按时间/大小保留；ack 不删 |
| 顺序 | 单队列单消费者 | 分区/流内有序，跨分区无序 |
| 路由 | RabbitMQ 最灵活；NATS subject；Kafka topic | 主要靠 topic/subject |
| 典型 | 任务队列、订单处理、延迟重试 | 事件日志、CDC、分析、回放、多下游 |

反模式：同步强依赖用 MQ；用 MQ 做跨服务 ACID；用队列做审计回放；大文件走 MQ（应对象存储 + claim check）；追求全局严格有序；消费端不做幂等。

---

## 6.7 动手实验

1. 100 条消息，处理成功后 ack/commit 前 kill 消费者：统计重复/丢失；
2. Kafka 3 分区同 key/不同 key 发 100 条，观察分区归属与顺序；扩分区看映射变化；
3. 3 broker RF=3/minISR=2，停 1 台继续写，停第 2 台观察 `NotEnoughReplicas`；
4. RabbitMQ quorum + `x-delivery-limit=3` + DLX，观察 `x-death`；对比 `nack(requeue=true)`；
5. NATS WorkQueue/Limits：ack 后 Stream 条数变化；AckWait 短于处理时间看红投；MaxDeliver 限制；
6. Outbox + 幂等消费：重复投递 100 次，副作用只执行 1 次。

---

## 6.8 深入阅读

- [Kafka 4.4 Design](https://kafka.apache.org/44/design/design/)｜[Producer Configs](https://kafka.apache.org/44/configuration/producer-configs/)｜[Consumer Configs](https://kafka.apache.org/44/configuration/consumer-configs/)｜[Monitoring](https://kafka.apache.org/44/operations/monitoring/)
- [RabbitMQ Quorum Queues](https://www.rabbitmq.com/docs/quorum-queues)｜[Reliability](https://www.rabbitmq.com/docs/reliability)｜[DLX](https://www.rabbitmq.com/docs/dlx)｜[Streams](https://www.rabbitmq.com/docs/streams)｜[Consumer Prefetch](https://www.rabbitmq.com/docs/consumer-prefetch)
- [NATS JetStream](https://docs.nats.io/learn/jetstream)｜[Ack](https://docs.nats.io/learn/jetstream/acknowledgment)｜[Retention](https://docs.nats.io/learn/jetstream/retention-policies)｜[Pull Consumers](https://docs.nats.io/learn/jetstream/pull-consumers)
- [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)｜[Idempotent Consumer](https://microservices.io/patterns/communication-style/idempotent-consumer.html)｜[Tyler Treat: You Cannot Have Exactly-Once Delivery](https://bravenewgeek.com/you-cannot-have-exactly-once-delivery/)

---

## 6.9 发散思考

1. 消息为什么会重复/丢失/乱序？分别怎么修？
2. Kafka 的 `acks=all`、`min.insync.replicas`、RF 怎么配？单机测试为何不能代表生产？
3. Rebalance 为什么会造成重复消费/延迟？怎样减少？
4. RabbitMQ `nack(requeue=true)` 为什么会造成热循环？4.3 后有什么变化？
5. NATS `MaxAckPending` 和 pull batch 怎么配？太小/太大会怎样？
6. 什么时候用队列、什么时候用流？你的业务能否接受回放/顺序粒度？
7. 毒消息怎么隔离？DLQ 重放如何避免再次打爆？
8. Outbox、Saga、2PC 怎么选？为什么不推荐跨服务 2PC？

---

## 本章小结

- 三者共同底座是至少一次；端到端一次效果靠幂等；
- Kafka 强在分区日志/生态；RabbitMQ 强在路由/quorum/DLX；NATS 强在轻量/JetStream/KV；
- 设计要点：ack、顺序、保留、重试/DLQ、outbox、监控与容量。
