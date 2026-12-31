# 03 并发与状态 Demo

## 文件

- `quota_race.py`：SQLite 复现并发扣费超扣，对比条件更新与幂等键；纯标准库。
- `rate_limit_algorithms.py`：固定窗口 / 令牌桶 / GCRA 在虚拟时间线上的放行对比；纯标准库。
- `redis_rate_limit.lua`：Redis 分布式令牌桶 Lua 脚本参考（需 Redis 6+ 才能执行）。

## 运行

```bash
cd 进阶版/03-并发与状态/demo
python3 quota_race.py
python3 rate_limit_algorithms.py
```

### quota_race.py 预期输出

```text
余额 50，并发请求各扣 1：
1) unsafe      : 成功 100 次, 最终余额  -50  <- 超扣
2) conditional : 成功  50 次, 最终余额    0  <- 正确
3) idempotent  : 成功  50 次, 最终余额    0  <- 重复投递不重复扣
```

### rate_limit_algorithms.py 看什么

固定窗口在 9.9s 和 10.0s 跨窗口边界时几乎放行两倍突发；令牌桶 / GCRA 用持续速率 + 突发容量把流量摊平，代价是部分合法突发会被拒。

## 动手实验

1. 把 `unsafe()` 改成先用 `threading.Lock` 保护：单机能修，多进程/多实例呢？
2. 把 `conditional()` 放到两个独立 SQLite 文件（模拟两个分库）里，思考为什么跨分片余额需要额外方案。
3. 把 `quota_race.py` 的「扣 1」改成「预扣 2、结算 1/2、失败退款」，写出状态表，验证崩溃/重复消息下账实一致。
4. 用 `redis_rate_limit.lua` 起两台网关共享一个 Redis，对比两台各用本机 `TokenBucket` 时的超发。
5. 给 Lua 脚本加一个 `clock_skew` 实验：用客户端时间而不是 Redis `TIME`，看回拨会发生什么。
6. 把 `quota_race.py` 的 `request_id` 从 100 个改成 200 个唯一请求（每单投递两次、共 400 次），验证重复投递不会重复扣。

## 没做完的部分（对应章节）

- 真实分布式锁/租约 + fencing token：见 03 模块第 2 章；
- 数据库行锁、乐观锁、etcd lease：见第 2 章；
- 队列 ack/心跳/DLQ、SSE 续流：见第 3 章；
- 生产级账本、outbox、对账：见第 2 章与 02 模块第 3 章。
