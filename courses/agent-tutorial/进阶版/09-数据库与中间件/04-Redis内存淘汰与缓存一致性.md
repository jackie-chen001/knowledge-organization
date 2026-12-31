# 第 4 章 Redis 内存、淘汰与缓存一致性

> 模块：09-数据库与中间件  
> 预计时间：3 小时

---

## 4.1 线上问题卡片

- Redis 内存突然涨到上限，开始淘汰 key，命中率掉到 30%；
- 一个大 Hash 有 50 万字段，`HGETALL` 把 Redis 主线程卡住 200ms；
- 热点商品 TTL 到期，1000 并发同时回源，DB CPU 100%；
- 更新 DB 后删缓存失败，旧值一直服务到 TTL 到期。

**Redis 的第一个边界是内存，第二个是一致性，第三个是故障窗口。**

---

## 4.2 数据结构与内存

| 类型 | 场景 | 编码/注意 |
| --- | --- | --- |
| String | 缓存值、计数、锁 token、Bitmap | `int`/`embstr`(≤44B)/`raw`；512MB 上限 |
| Hash | 对象、会话属性 | 小对象用 `listpack`；超过阈值转 `hashtable`；大 Hash 是 big key |
| List | 简单队列/栈 | `quicklist`；中间索引 O(N)；没有 ack，不适合可靠队列 |
| Set | 标签、去重、集合运算 | `intset`/`listpack`/`hashtable` |
| ZSet | 排行榜、延迟队列、滑动窗口 | `listpack`/skiplist+hashtable；score 是 double |
| Bitmap | 签到/布尔位 | 稀疏高位会分配大空洞 |
| HyperLogLog | UV 估算 | 最坏约 12KB，标准误差 0.81%，不能取成员/删除单元素 |
| GEO | 附近门店 | 基于 ZSet 的 52-bit geohash，Haversine，官方提示最坏误差约 0.5% |
| Stream | 任务/事件流 | 消息 ID、consumer group、PEL；不裁剪会无限增长 |

**`maxmemory` 不是 RSS 硬上限**：复制缓冲区、Lua、客户端输出缓冲区、碎片都可能让 RSS 更高。

big key 阈值没有官方标准；工程上常见「1 万元素/1MB」自查线。删除大 key 用 `UNLINK`，读取用 `HSCAN`/`SSCAN`/`ZSCAN` 分页，避免 `HGETALL`/`KEYS *`。

```bash
redis-cli HSET user:1 name alice
redis-cli OBJECT ENCODING user:1          # listpack
redis-cli --bigkeys -i 0.1
redis-cli --memkeys -i 0.1
```

---

## 4.3 过期与淘汰

- 过期：惰性删除 + 周期性抽样主动删除；
- 淘汰策略：`noeviction`、`allkeys-lru/lfu/random`、`volatile-lru/lfu/random/ttl`；Redis 8.6 新增 `allkeys-lrm`（按最近修改）；
- LRU/LFU 是近似抽样（默认 `maxmemory-samples 5`）；
- `volatile-*` 在没有 TTL key 时近似 `noeviction`；
- 缓存与持久 key 尽量拆实例。

```bash
redis-cli CONFIG SET maxmemory 32mb
redis-cli CONFIG SET maxmemory-policy allkeys-lfu
redis-cli INFO stats | egrep 'evicted_keys|expired_keys|keyspace_hits|keyspace_misses'
```

### 缓存三件套

| 问题 | 触发 | 对策 |
| --- | --- | --- |
| 穿透 | 查不存在数据，缓存和 DB 都没有 | 参数校验、短 TTL 负缓存、Bloom Filter、限流 |
| 击穿 | 单个热 key 过期瞬间并发回源 | singleflight、互斥重建、逻辑过期、XFetch |
| 雪崩 | 大量 key 同时过期/Redis 不可用 | TTL 抖动、预热、多级缓存、熔断降级 |

TTL 抖动：写入时 `expire = base + random(0, base*0.2)`，不要在读取时重置。

---

## 4.4 缓存一致性

**Cache-Aside 脏窗口**：

1. 读 miss 读到旧值 v1；
2. 写请求更新 DB 为 v2 并删缓存；
3. 读请求把 v1 写回缓存。

缓解：

- 短 TTL 兜底；
- 延迟双删只能缩小窗口，不保证一致；
- 版本化缓存：value 带版本，Lua 比较版本后才覆盖；
- CDC/outbox 异步失效 + 重试；
- 读多写少的热点：singleflight + 逻辑过期 + 异步刷新。

版本化写入 Lua 示例：

```lua
-- KEYS[1]=cache key, ARGV[1]=version, ARGV[2]=payload, ARGV[3]=ttl_ms
local cur = redis.call("HGET", KEYS[1], "v")
if (not cur) or tonumber(ARGV[1]) >= tonumber(cur) then
  redis.call("HSET", KEYS[1], "v", ARGV[1], "payload", ARGV[2])
  redis.call("PEXPIRE", KEYS[1], ARGV[3])
  return 1
end
return 0
```

注意：它只防「旧版本覆盖新版本」；删除/过期窗口仍需 TTL 和业务兜底。

---

## 4.5 动手实验

1. 建 30 万字段 Hash，`--bigkeys`/`--memkeys` 找出它；对比 `HGETALL` 与 `HSCAN`、`DEL` 与 `UNLINK`；
2. `maxmemory 32mb`，对比 `noeviction`/`allkeys-lru`/`allkeys-lfu` 的命中率/淘汰；
3. Python + Redis 模拟 200ms DB：TTL 2s，过期瞬间 100 并发，对比无保护/singleflight/互斥/逻辑过期；
4. 构造「读旧值回填」交错，加版本化 Lua 后看陈旧覆盖是否被拒；
5. 模拟 Pub/Sub 订阅者断线，观察缓存失效事件丢失。

---

## 4.6 深入阅读

- [Redis Data Types](https://redis.io/docs/latest/develop/data-types/)｜[OBJECT ENCODING](https://redis.io/docs/latest/commands/object-encoding/)｜[Key Eviction](https://redis.io/docs/latest/develop/reference/eviction/)｜[EXPIRE](https://redis.io/docs/latest/commands/expire/)
- [Memory optimization](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/memory-optimization/)｜[Latency](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/latency/)
- [Cache-Aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)｜[AWS Caching challenges](https://aws.amazon.com/builders-library/caching-challenges-and-strategies/)｜[singleflight](https://pkg.go.dev/golang.org/x/sync/singleflight)｜[XFetch](https://www.vldb.org/pvldb/vol8/p886-vattani.pdf)｜[Scaling Memcache at Facebook](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala)

---

## 4.7 发散思考

1. 为什么 `maxmemory` 不是 RSS 硬上限？你还该看哪些指标？
2. big key 除了占内存，还有哪些危险（删除/迁移/复制/AOF）？
3. LRU 和 LFU 怎么选？为什么 Redis 的 LRU 是近似算法？
4. 缓存穿透、击穿、雪崩分别如何复现与防护？
5. 延迟双删能保证强一致吗？为什么？
6. 版本化缓存能解决什么、不能解决什么？
7. 读路径上什么情况下不能用缓存（强一致/敏感数据/带副作用）？

---

## 本章小结

- 数据结构选型 + 编码 + big key 决定内存与延迟；
- 过期/淘汰策略与缓存三件套；
- 缓存一致性是产品决策：短 TTL、版本、CDC/outbox、singleflight；
- 不要用缓存掩盖正确性问题。
