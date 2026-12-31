# 09 数据库与中间件

> 面向后端开发者/架构学习者。  
> 目标：把 PostgreSQL、Redis、消息队列、Docker、Nginx 从「会用命令」讲到「懂机制、会排障、能做架构取舍」。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [PostgreSQL 索引与执行计划](01-PostgreSQL索引与执行计划.md) | B-tree/复合索引最左前缀、部分/表达式/INCLUDE、GIN/GiST/BRIN、EXPLAIN ANALYZE、统计信息、Join/N+1 | 对 10 万行表对比 `SCAN`→`SEARCH`；读执行计划写优化报告 |
| 2 | [PostgreSQL 事务、MVCC 与锁](02-PostgreSQL事务MVCC与锁.md) | 隔离级别/异常/SSI、MVCC、xsmin/xmax、VACUUM/膨胀、行锁/死锁、advisory lock、SKIP LOCKED 队列 | 复现不可重复读/写偏斜/死锁；实现 SKIP LOCKED 任务领取 |
| 3 | [PostgreSQL 复制、备份与运维](03-PostgreSQL复制备份与运维.md) | 物理/逻辑复制、复制延迟、PITR/备份恢复、PgBouncer、参数、RLS/安全、pg_stat_statements、pgvector | 写一份 RTO/RPO 与恢复演练记录；连接池压测 |
| 4 | [Redis 内存、淘汰与缓存一致性](04-Redis内存淘汰与缓存一致性.md) | 数据结构/编码/big key、TTL/淘汰策略、缓存击穿/雪崩/穿透、singleflight、写后失效/版本化缓存 | 模拟缓存击穿与 TTL 抖动；对比版本化写入 |
| 5 | [Redis 持久化、高可用、事务与 Streams](05-Redis持久化高可用事务与Streams.md) | RDB/AOF、主从/Sentinel/Cluster、hash tag、Lua/事务、锁、Pub/Sub vs Streams、PEL、XAUTOCLAIM | 设计一个 RPO/RTO 方案；Stream consumer group 实验 |
| 6 | [消息队列：Kafka / RabbitMQ / NATS](06-消息队列KafkaRabbitMQNats.md) | 投递语义、ack、分区/消费组、ISR/acks、保留/回放、重试/DLQ、outbox、选型矩阵 | 用 3 选 1 矩阵做选型；复现重复消费与积压 |
| 7 | [Docker：镜像、构建与运行时安全](07-Docker镜像构建与运行时安全.md) | 分层/缓存、多阶段、buildx、digest/签名/SBOM、ENTRYPOINT/信号、非 root/cap-drop/只读、资源限制、网络/存储/Compose、供应链 | 写一个多阶段 Dockerfile；验证优雅停机与资源限制 |
| 8 | [Nginx：反向代理、缓存、TLS 与排障](08-Nginx反向代理缓存TLS与排障.md) | location/proxy_pass、upstream、keepalive/超时、缓冲/SSE/WS、缓存/304、limit_req、TLS/SNI/HTTP2/3、CORS/CSP 安全头、XFF 信任边界、Linux 网络排障 | 配置 SSE 代理与限流；复现 XFF 伪造与 TLS 证书链问题 |

## Demo / 配置样例

| 文件 | 路径 | 用途 |
| --- | --- | --- |
| SQLite 索引与执行计划实验 | [demo/sqlite_index_demo.py](demo/sqlite_index_demo.py) | 纯标准库建 5 万行表，对比建索引前后 `EXPLAIN QUERY PLAN` |
| PostgreSQL 实验 SQL 集 | [demo/postgres_labs.sql](demo/postgres_labs.sql) | MVCC、隔离级别、死锁、SKIP LOCKED、EXPLAIN、RLS 参考（需 PG 19） |
| Dockerfile 样例 | [demo/Dockerfile.example](demo/Dockerfile.example) | 多阶段 + 非 root + 只读 + healthcheck 参考 |
| Compose 样例 | [demo/compose.example.yml](demo/compose.example.yml) | healthcheck、profiles、secrets、网络与卷参考 |
| Nginx 配置样例 | [demo/nginx.conf.example](demo/nginx.conf.example) | 反向代理、SSE、限流、缓存、安全头参考 |

> 本机没有 PostgreSQL/Redis/Kafka/Docker 镜像，相关实验以 SQL/配置/步骤给出，未实跑；SQLite demo 与脚本可本机运行。

## 深入阅读

### PostgreSQL
- [PG 19 文档](https://www.postgresql.org/docs/19/index.html)｜[Indexes](https://www.postgresql.org/docs/19/indexes.html)｜[Using EXPLAIN](https://www.postgresql.org/docs/19/using-explain.html)｜[Transaction Isolation](https://www.postgresql.org/docs/19/transaction-iso.html)
- [MVCC](https://www.postgresql.org/docs/19/mvcc.html)｜[Explicit Locking](https://www.postgresql.org/docs/19/explicit-locking.html)｜[Routine Vacuuming](https://www.postgresql.org/docs/19/routine-vacuuming.html)｜[Backup/PITR](https://www.postgresql.org/docs/19/continuous-archiving.html)
- [Use The Index, Luke](https://use-the-index-luke.com/)｜[The Internals of PostgreSQL](https://www.interdb.jp/pg/)｜[PG Wiki: Don't Do This](https://wiki.postgresql.org/wiki/Don%27t_Do_This)

### Redis
- [Redis Data Types](https://redis.io/docs/latest/develop/data-types/)｜[Key Eviction](https://redis.io/docs/latest/develop/reference/eviction/)｜[Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)｜[Replication](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/)｜[Sentinel](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/)｜[Cluster](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)
- [Transactions](https://redis.io/docs/latest/develop/using-commands/transactions/)｜[Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/)｜[Streams](https://redis.io/docs/latest/develop/data-types/streams/)｜[Security/ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)
- [Kleppmann: Distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)｜[antirez: Is Redlock safe?](https://antirez.com/news/101)｜[Scaling Memcache at Facebook](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala)

### 消息队列
- [Kafka 4.4 Design](https://kafka.apache.org/44/design/design/)｜[Consumer Configs](https://kafka.apache.org/44/configuration/consumer-configs/)｜[Monitoring](https://kafka.apache.org/44/operations/monitoring/)
- [RabbitMQ Quorum Queues](https://www.rabbitmq.com/docs/quorum-queues)｜[Reliability](https://www.rabbitmq.com/docs/reliability)｜[DLX](https://www.rabbitmq.com/docs/dlx)｜[Streams](https://www.rabbitmq.com/docs/streams)
- [NATS JetStream](https://docs.nats.io/learn/jetstream)｜[Ack](https://docs.nats.io/learn/jetstream/acknowledgment)｜[Retention Policies](https://docs.nats.io/learn/jetstream/retention-policies)
- [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)｜[Saga](https://microservices.io/patterns/data/saga.html)｜[AWS: retries/backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

### Docker / Nginx
- [Docker Best Practices](https://docs.docker.com/build/building/best-practices/)｜[Multi-stage](https://docs.docker.com/build/building/multi-stage/)｜[Build secrets](https://docs.docker.com/build/building/secrets/)｜[Engine security](https://docs.docker.com/engine/security/)｜[Rootless](https://docs.docker.com/engine/security/rootless/)｜[Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)｜[Compose production](https://docs.docker.com/compose/how-tos/production/)｜[OWASP Docker](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
- [Nginx Docs](https://nginx.org/en/docs/)｜[Proxy Module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)｜[Upstream](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)｜[WebSocket](https://nginx.org/en/docs/http/websocket.html)｜[Limit Req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html)｜[SSL](https://nginx.org/en/docs/http/ngx_http_ssl_module.html)
- [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html)｜[RFC 9114](https://www.rfc-editor.org/rfc/rfc9114.html)｜[RFC 8446 TLS1.3](https://www.rfc-editor.org/rfc/rfc8446.html)

## 发散思考

1. 索引不是越多越好：什么情况下加索引会让系统更慢？
2. `VACUUM` 为什么不能随便 `VACUUM FULL`？长事务为什么会拖住整个库的清理？
3. 主从延迟下「写完立刻读」为什么读不到？有哪些解法，各自代价？
4. Redis 的 RDB/AOF、Sentinel、Cluster 都在解决什么问题？你的业务 RPO/RTO 是多少？
5. Streams 和 Kafka 都能做队列，什么时候用哪个？什么时候根本不该用 MQ？
6. 容器不是小 VM：`--privileged`、挂 docker.sock、非 root、只读根文件系统，分别防什么、不防什么？
7. Nginx 的 `proxy_read_timeout` 为什么不是总超时？SSE 为什么会「憋一堆才出来」？
8. 你被 XFF 伪造/缓存串租户/连接池耗尽坑过吗？怎么用配置和测试兜底？
9. 选型时你会用「吞吐/延迟/运维成本/团队能力/生态」中的哪几个维度做决策矩阵？为什么不是只看 benchmark？

## 完成标准

- 能用 `EXPLAIN` 和索引设计解释一次慢查询优化；
- 能复现并修复 MVCC/隔离级别/死锁/SKIP LOCKED 场景；
- 能说清 Redis 持久化/高可用/缓存的取舍；
- 能按业务选择 MQ 类型并设计 ack/重试/DLQ/幂等；
- 能写一个多阶段、非 root、资源受限的 Dockerfile 和一份可用的 Nginx 配置。
