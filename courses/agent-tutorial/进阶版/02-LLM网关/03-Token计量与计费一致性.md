# 第 3 章 Token 计量与计费一致性

> 模块：02-LLM网关  
> 对应项目：V1 网关  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`lib/ledger.py`、`services/gateway.py`）  
> 预计时间：3 小时  
> 配套 demo：[../03-并发与状态/demo/quota_race.py](../03-并发与状态/demo/quota_race.py)

---

## 3.1 线上问题卡片

周五对账，财务发现：

- 一个预算上限 **$10** 的 API Key，本月实际花了 **$217**（LiteLLM #26672 的真实报告）；
- 另一个复现实验里，预算 **$1.0**，两个副本交替发了 8 次请求，全部 200，最终 Spend 是 **$1.6**（LiteLLM #52034）；
- 同一请求因为上游超时重试两次，被扣了 3 次费用。

原因不是「有人偷钱」，而是：

- 预算检查读的是各 Pod 本地缓存，策略过期；
- 「先检查余额、再发请求、最后扣费」不是原子操作；
- 重试没有幂等键，上游调用次数 ≠ 业务请求次数；
- 流式响应在结束时才拿到 usage，中途断开/重试时口径混乱。

**计费是分布式系统问题，不是加一个 `balance -= cost` 就完了。**

---

## 3.2 先区分三本账

| 账 | 记什么 | 存储 | 可信度 |
| --- | --- | --- | --- |
| 用量事件（usage event） | 每次模型调用的 token、模型、租户、请求 ID、上游、时间 | append-only 表 / 队列 | 事实来源 |
| 余额/额度账本（ledger） | 预扣、结算、退款、充值、调整 | 数据库事务/双录 | 钱的真相 |
| 缓存计数（counter） | Redis 快速余额/限流计数 | Redis | 可丢、可重建，不能当真相 |

原则：

- **Redis 可以丢，账本不能丢**；
- **账本只追加（append-only）**，冲正用反向分录/退款，不直接改历史；
- 每个事件有唯一 `usage_id` / `idempotency_key`；
- 所有金额用整数最小单位（分/厘），不要用浮点数存储。

---

## 3.3 为什么必须「预扣」

流式请求的输入 token 可以提前估算，输出 token 要到结束才知道。如果等结束再扣：

- 100 个并发请求都读到余额 10，全部放行，最后余额变负；
- 上游余额/预算耗尽时已经花了钱；
- 崩溃后不知道哪些请求该扣。

两阶段方案：

```
1. 预授权（reserve）：按估算上限（或租户级预留）原子冻结额度
2. 调用上游：如果失败/未开始，进入释放或按实际结算
3. 结算（settle）：按真实 usage 计算费用，多退少补
4. 释放（release）：未使用部分回滚
5. 对账（reconcile）：定时找出负余额、未释放预扣、重复事件
```

### 估算上限怎么定

- 输入 token：估算 + 安全系数（例如 1.2）；
- 输出 token：`max_tokens`（请求里显式设置；没有则用模型上限/业务上限）；
- 预扣金额 = 输入估算 × 输入单价 + 最大输出 × 输出单价 + 缓存/推理 token 预留；
- 预扣不能太小（否则并发穿透），也不能太大（会冻结租户可用额度）。

---

## 3.4 并发下怎么保证不超卖

### 方案 A：数据库条件更新 + 账本事务

```sql
BEGIN;
-- 1) 尝试预留
UPDATE accounts
SET available = available - :reserve
WHERE id = :account_id AND available >= :reserve;
-- rowcount = 0 表示余额不足，回滚
INSERT INTO ledger_entries(id, account_id, type, amount, ref_id, created_at)
VALUES (:id, :account_id, 'reserve', -:reserve, :request_id, now());
COMMIT;
```

结算时：

```sql
BEGIN;
-- 多退少补：actual <= reserve 时退回差额；actual > reserve 时补扣（可能余额不足）
UPDATE accounts SET available = available + (:reserve - :actual) WHERE id = :account_id;
INSERT INTO ledger_entries(... 'settle', ...);
COMMIT;
```

### 方案 B：Redis Lua 预扣 + 异步落账

- 优点：低延迟、原子；
- 缺点：Redis 持久性/主从切换可能丢；必须用 DB 账本 + 对账兜底；
- 不能把 Redis 当唯一真相。

### 方案 C：数据库行锁/乐观锁

- `SELECT ... FOR UPDATE`：简单但热点行锁严重（New API #5698 中每请求更新用户额度行，出现约 2s 行锁）；
- 乐观锁 `version`：冲突重试，热点下重试风暴；
- 适用：单租户请求量不高、或按租户分片后。

### 幂等

- 每次业务请求生成唯一 `request_id`；
- 预扣、结算、退款都带 `request_id` + 幂等键；
- 重复投递/重试时先查已有结果，不重复扣；
- 唯一索引兜底：`UNIQUE(account_id, request_id, type)`。

---

## 3.5 流式 usage 的坑

- 有些上游只在最后一个 chunk 返回 `usage`；
- 流中断时可能拿不到 usage：需要按已输出 token 估算（并标记 `estimated`）或按约定不计费；
- 不同供应商字段不同：`prompt_tokens`、`completion_tokens`、`total_tokens`、`cache_read_input_tokens`、`reasoning_tokens`；
- prompt caching 会让缓存读取 token 单价不同（Anthropic 约 0.1×，OpenAI 最高约 95% 折扣），账本要分项；
- 上游 fallback/重试时，失败调用如果上游收了费，也要记录；不能只记成功的那次。

---

## 3.6 429 与错误分类：计费相关

至少区分：

| 类型 | 示例 | 是否重试 | 是否扣费/继续 |
| --- | --- | --- | --- |
| 限流 | 429 `rate_limit_error` | 可，按 `Retry-After` + 退避 | 未产生输出，可重试 |
| ramp limit | Anthropic `ramp_limit_exceeded` | 退避，不立刻重试 | 同上 |
| 配额/余额耗尽 | `insufficient_quota`、余额不足 | **不重试** | 标记账户，停止/告警 |
| 支出上限 | `enforced_spend_limit_reached` | **不重试**，无 `retry-after` | 停服/人工 |
| 鉴权失败 | 401/403 | **不重试** | 告警 |
| 参数错误 | 400 | **不重试** | 返回客户端 |
| 上游异常 | 500/502/503/连接错误 | 有预算地重试/fallback | 记录尝试 |
| 流中失败 | 已输出部分后断开 | 不透明重试 | 错误事件 + 已产生用量记账 |

> LiteLLM #32785：`insufficient_quota` 与普通 429 被归到同一类，在 `num_retries=3` 下仍发了 4 次上游请求，耗时约 9.6 秒。分类错，既烧钱又烧时间。

---

## 3.7 动手实验

### 实验 A：并发扣费

```bash
cd 进阶版/03-并发与状态/demo
python3 quota_race.py
```

- `unsafe`：check-then-act，余额变 -50；
- `conditional`：条件更新，余额 0；
- `idempotent`：重复投递不重复扣。

### 实验 B：加预扣与结算

在 `quota_race.py` 基础上实现：

1. `requests` 表增加状态 `reserved`/`settled`/`released`；
2. 请求前按 `estimate=2` 预扣，余额不足拒绝；
3. 响应后按 `actual=1` 结算，退回 1；
4. 模拟同一 `request_id` 重复回调两次，验证只结算一次；
5. 模拟进程在预扣后崩溃，写一个对账脚本找回超时未结算的 reservation 并释放。

### 实验 C：429 分类

用 `mock-429`、`mock-401`、`mock-500` 各发一次，记录：

- 网关重试次数；
- 上游请求总次数；
- 耗时；
- 客户端看到的状态码/错误体；
- 在账本里写了什么。

如果没有账本，至少写一个内存表记录 `attempt_id`、`request_id`、`status`。

---

## 3.8 指标

- 账实差 = |账本扣费 − 上游账单| / 上游账单；
- 预扣未释放数量 / 金额；
- 重复扣费次数；
- 计费链路耗时 p99；
- 负余额账户数；
- 对账差异条数。

---

## 3.9 发散思考

1. 预扣额度按 `max_tokens` 冻结，如果用户请求里 `max_tokens=100000`，预扣会不会把租户额度全部冻住？怎么设计？
2. 上游在流到一半时断开，没有返回 usage：按估算扣、不扣、还是人工确认？三种选择的业务影响？
3. 如果 Redis 和数据库余额不一致，以谁为准？如何修复？
4. 一个租户有多个 API Key，预算是按 Key 还是按租户？共享池和独立池怎么选？
5. 上游账单延迟 2 小时才到，你怎么做实时风控和日终对账？
6. 重试导致上游被调用多次，但客户只成功收到一次回答：客户该付几次钱？上游成本怎么核算？
7. 如果价格/模型倍率在月中变更，在途请求按旧价还是新价结算？怎么记录？
8. 账本用「双录」还是「单账 + 反向分录」？各自的审计与查询怎么实现？

---

## 本章小结

- 计费 = 用量事件（事实）+ 账本（钱）+ 缓存（加速），三者不能混为一谈；
- 流式输出必须「预扣 → 结算/释放」，不能后置扣；
- 并发正确性靠数据库事务/条件更新/唯一约束/幂等，不靠单机锁或 Redis 独立保障；
- 429 要分类，配额/余额/支出上限绝不能当普通限流重试；
- 账本要分项（输入、输出、缓存、推理），并做周期性对账。

下一章：[第 4 章 路由、回退与稳定性](04-路由回退与稳定性.md)
