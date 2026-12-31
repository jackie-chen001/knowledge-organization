# 第 5 章 Redis 持久化、高可用、事务与 Streams

> 模块：09-数据库与中间件  
> 预计时间：3 小时

---

## 5.1 线上问题卡片

- Redis 主节点宕机，Sentinel 切换后发现丢了最近 1 秒写入；
- 锁过期后旧持有者继续写，覆盖了别人；
- Lua 脚本里遍历一个大集合，整个实例 `BUSY`；
- 用 Pub/Sub 传订单事件，消费者重启期间消息全丢。

**高可用不等于不丢数据；原子性不等于事务回滚。**

---

## 5.2 持久化：RDB / AOF

| 方案 | 丢失窗口 | 恢复速度 | 代价 |
| --- | --- | --- | --- |
| RDB | 上次快照之后的数据 | 较快、文件紧凑 | 间隔内丢数据；`fork` 延迟/内存峰值 |
| AOF | 取决于 `appendfsync` | 取决于文件大小/rewrite | 文件大；fsync 影响尾延迟；rewrite 需 fork |
| RDB+AOF 混合 | 取决于 AOF | 基座 RDB + 尾部 AOF | 管理复杂度 |

- `appendfsync always`：最安全最慢；`everysec`：最多约 1 秒；`no`：交给 OS；
- 同时开启 AOF/RDB 时，重启优先加载 AOF；
- AOF 重写、RDB 快照都会 fork；THP 会放大 COW 延迟/内存；
- 监控 `latest_fork_usec`、`aof_delayed_fsync`、`rdb_last_bgsave_status`。

---

## 5.3 主从、Sentinel、Cluster

- 主从默认**异步复制**：主回复客户端不等副本；failover 可能丢已确认写；
- `WAIT numreplicas timeout` 只是等待副本确认，**不能把 Redis 变成 CP**；
- `min-replicas-to-write` + `min-replicas-max-lag` 用可用性换更小丢写窗口；
- Sentinel：quorum 只判定 ODOWN；failover 需多数 Sentinel 选举 leader；至少 3 个分布在不同故障域；
- Cluster：16384 slots，`CRC16(key) mod 16384`；hash tag `{...}` 固定同 slot；
- `MOVED` 永久重定向，`ASK` 迁移中临时重定向（先发 `ASKING`）；
- Cluster 多 key 命令/Lua/事务要求同 slot；只支持 DB 0；
- 客户端要有超时/重试/幂等，避免 failover 时重复写。

```bash
redis-cli INFO replication
redis-cli -p 26379 SENTINEL ckquorum mymaster
redis-cli -p 7001 CLUSTER INFO
redis-cli -p 7001 CLUSTER KEYSLOT 'user:{42}:profile'
redis-cli -c -p 7001 MGET 'user:{42}:a' 'user:{42}:b'
```

---

## 5.4 事务、Lua 与锁

- `MULTI/EXEC` 保证串行执行，但**执行期错误不回滚**（其他命令继续）；
- `WATCH` 是乐观 CAS，冲突时 `EXEC` 返回 nil，需要重试（带退避）；
- Lua 原子执行但**阻塞整个实例**；脚本内错误不回滚已执行写；key 必须显式放 `KEYS`；Cluster 中同 slot；
- `EVAL` 缓存重启会丢，生产用 `EVALSHA` + `NOSCRIPT` 回退，或 Redis Functions；
- 脚本用 Redis `TIME`（服务端时间），不要用客户端时间；
- 锁：`SET key token NX PX ttl` + token 校验释放/续期；fencing token（见 `03-并发与状态/02-锁竞争与分布式协调.md`）；
- 主从切换可能丢锁；正确性靠资源端 fencing/CAS，不靠 Redis 锁本身。

```lua
-- 安全释放：只删自己的锁
if redis.call("GET", KEYS[1]) == ARGV[1] then
  return redis.call("DEL", KEYS[1])
end
return 0
```

---

## 5.5 Pub/Sub vs Streams

- Pub/Sub：**at-most-once**；不保存、不 ack、不重放；订阅者断线消息丢失；
- Streams：追加日志；消息 ID `时间戳-序号`；consumer group、PEL、`XACK`、`XAUTOCLAIM`；
- `XREADGROUP ... >` 读新消息；`XREADGROUP ... 0` 读该消费者 PEL；
- pending 消息不 ack 会堆积；消费者崩溃用 `XAUTOCLAIM` 接管（按 idle）；
- `MAXLEN ~` 近似裁剪；`MAXLEN` 精确裁剪昂贵；
- Streams 仍是至少一次语义，消费者必须幂等；不要当长期事件总线（用 Kafka/对象存储）。

```text
XGROUP CREATE jobs g $ MKSTREAM
XADD jobs MAXLEN ~ 10000 * type email id 1
XREADGROUP GROUP g c1 COUNT 10 STREAMS jobs >
XPENDING jobs g
XAUTOCLAIM jobs g c2 60000 0-0 COUNT 10
XACK jobs g <id>
```

---

## 5.6 运维、安全与观测

- `INFO memory/stats/replication/persistence/clients`；
- `SLOWLOG GET 10`（只统计命令执行时间，不含网络/排队）；
- `--latency-history`、`LATENCY DOCTOR`；
- `--bigkeys`/`--memkeys`/`--hotkeys`（hotkeys 仅 LFU）；
- `MONITOR` 生产禁用；`KEYS *` 禁用；
- ACL：最小权限用户、key 模式、`-@dangerous`；TLS 覆盖客户端/复制/Sentinel；不暴露公网；
- `rename-command` 已 deprecated，优先 ACL。

---

## 5.7 动手实验

1. 用一次性实例分别测试 RDB/`everysec`/`always`：写入后 `kill -9` 重启，统计丢失写数量；
2. 主备环境暂停复制/`CLIENT PAUSE`，测陈旧读、`WAIT` 延迟与 `min-replicas` 写入拒绝；
3. Cluster 3 主：对比无 hash tag 的 `MGET` 失败与带 hash tag 成功；观察 MOVED/ASK；
4. 用 `SET NX PX` 写锁、续期、fencing 实验；
5. Streams：c1 读 20 只 ack 10 后"崩溃"，`XPENDING`、`XAUTOCLAIM` 接管；
6. `SLOWLOG`/`--latency-history` 定位一个慢 Lua。

---

## 5.8 深入阅读

- [Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)｜[Replication](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/)｜[Sentinel](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/)｜[Cluster Spec](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)
- [Transactions](https://redis.io/docs/latest/develop/using-commands/transactions/)｜[Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/)｜[Streams](https://redis.io/docs/latest/develop/data-types/streams/)｜[XAUTOCLAIM](https://redis.io/docs/latest/commands/xautoclaim/)
- [Security](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)｜[ACL](https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/)｜[Diagnosing latency](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/)
- [Kleppmann: Distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)｜[antirez: Is Redlock safe?](https://antirez.com/news/101)

---

## 5.9 发散思考

1. RPO/RTO 各是多少时该选 RDB/AOF/混合？`everysec` 真的只丢 1 秒吗？
2. 为什么 `WAIT` 不能把 Redis 变成强一致？failover 默认提升哪个副本？
3. Sentinel quorum 和多数派选举有什么区别？2 节点集群为什么不行？
4. Cluster 为什么要求 key 同 slot？hash tag 怎么设计？
5. Redis 事务不回滚，和数据库事务有什么本质差异？
6. 长 Lua 脚本为什么危险？怎么写出可中止、可维护的脚本？
7. Streams 和 Kafka 的取舍？什么时候用 Pub/Sub 就够了？
8. 限流、锁、会话、缓存分别该用什么 Redis 能力？哪些不该放 Redis？

---

## 本章小结

- 持久化有丢数窗口；fork/fsync 影响延迟；
- 复制异步、Sentinel 多数派、Cluster slot/hash tag；
- 事务不回滚、Lua 阻塞、锁需 token/fencing；
- Pub/Sub 不持久，Streams 有 PEL/claim；生产看 INFO/SLOWLOG/ACL。
