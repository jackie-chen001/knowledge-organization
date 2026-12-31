# 第 2 章 PostgreSQL 事务、MVCC 与锁

> 模块：09-数据库与中间件  
> 预计时间：3.5 小时  
> 配套 SQL：[demo/postgres_labs.sql](demo/postgres_labs.sql)

---

## 2.1 线上问题卡片

- 两个值班医生同时请假，系统允许「至少一人在岗」的规则被两边同时突破（写偏斜）；
- 一个长事务跑了 2 小时，表膨胀、`VACUUM` 清不掉，磁盘报警；
- 批量任务按不同顺序更新两行，死锁日志每天几条；
- 每请求 `UPDATE users SET quota = quota - 1` 出现 2 秒行锁（New API #5698 类似）。

**事务隔离不是「选最高级就完事」，MVCC 和锁是性能与正确性的双刃剑。**

---

## 2.2 隔离级别与异常

| 级别 | 脏读 | 不可重复读 | 幻读 | 序列化异常 |
| --- | --- | --- | --- | --- |
| Read Committed（默认） | 否 | 可能 | 可能 | 可能 |
| Repeatable Read（PG） | 否 | 否 | PG 否 | 可能 |
| Serializable（SSI） | 否 | 否 | 否 | 否 |

- PG 的 Read Uncommitted 等同 Read Committed；
- RR/Serializable 并发更新可能报 `40001` 序列化失败，**应用必须重试整个事务**；
- 序列不回滚；`now()` 是事务开始时间。

写偏斜实验（两会话）：

```sql
CREATE TABLE on_call (name text PRIMARY KEY, shift text, on_call boolean);
INSERT INTO on_call VALUES ('alice','night',true),('bob','night',true);
-- A/B 都先 SELECT count(*) ... 看到 2，然后 A 改 alice、B 改 bob
-- REPEATABLE READ 下可能都提交，最终 0 人在岗；SERIALIZABLE 下至少一个 40001
```

---

## 2.3 MVCC 与 VACUUM

- 每行有 `xmin`（插入事务）、`xmax`（删除/更新事务）、`ctid`（物理位置，会变）；
- UPDATE 产生新版本；旧快照读旧值；读不阻塞写、写不阻塞读；
- 长事务 / `idle in transaction` / 复制槽会拖住 `xmin` 水位，使死元组无法清理；
- `VACUUM` 回收死元组但通常不还文件给 OS；`VACUUM FULL` 持 `ACCESS EXCLUSIVE`，日常不要跑；
- 自动清理阈值：默认 50 + 20%，PG 18 起有上限 1 亿；`autovacuum_freeze_max_age` 默认 2 亿。

```sql
SELECT n_live_tup, n_dead_tup FROM pg_stat_user_tables WHERE relname='bloat_demo';
SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY 2 DESC;
VACUUM (VERBOSE, ANALYZE) bloat_demo;
```

---

## 2.4 锁与死锁

- 只有 `ACCESS EXCLUSIVE` 阻塞普通 SELECT；行锁只阻塞同行的写/加锁者；
- `FOR UPDATE / FOR NO KEY UPDATE / FOR SHARE / FOR KEY SHARE`；
- PG 自动检测死锁并中止一方（`40P01`）；`lock_timeout` 超时报 `55P03`；
- 统一加锁顺序（如 `ORDER BY id`）；事务短小；迁移设 `lock_timeout`。

```sql
SET lock_timeout = '2s';
SELECT pg_try_advisory_xact_lock(hashtext('cron:rebuild-report'));
SELECT pid, pg_blocking_pids(pid), state, wait_event_type, wait_event, left(query,80)
FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;
```

### SKIP LOCKED 做队列

```sql
CREATE INDEX jobs_claim_idx ON jobs (run_at, id) WHERE status = 'queued';

WITH next_job AS (
  SELECT id FROM jobs WHERE status='queued' AND run_at <= now()
  ORDER BY run_at, id LIMIT 1 FOR UPDATE SKIP LOCKED
)
UPDATE jobs j SET status='running', attempts=attempts+1,
  locked_by='worker-1', locked_until=now()+interval '5 minutes'
FROM next_job n WHERE j.id=n.id RETURNING j.id, j.attempts;
```

注意：`SKIP LOCKED` 结果视图不一致，只适合队列类表；仍需租约回收和重试上限。

---

## 2.5 动手实验

按 `demo/postgres_labs.sql` 在 PG 19 跑：

1. 两会话复现不可重复读、写偏斜（RR vs Serializable）；
2. 复现死锁（A 锁 1 等 2，B 锁 2 等 1），查 `pg_blocking_pids`；
3. 用 `SKIP LOCKED` 起 3 个 worker 领取任务，统计是否重复；
4. 造 20 万行更新，观察 `n_dead_tup`、`VACUUM`、`age(datfrozenxid)`；
5. 用 `pgbench` 或脚本对比「先查后改」与条件更新的吞吐/正确性。

---

## 2.6 深入阅读

- [PG 19: Transaction Isolation](https://www.postgresql.org/docs/19/transaction-iso.html)｜[MVCC](https://www.postgresql.org/docs/19/mvcc.html)｜[Explicit Locking](https://www.postgresql.org/docs/19/explicit-locking.html)｜[Routine Vacuuming](https://www.postgresql.org/docs/19/routine-vacuuming.html)
- [The Internals of PostgreSQL](https://www.interdb.jp/pg/)｜[SSI 论文](https://arxiv.org/abs/1208.4179)｜[PG Wiki: Lock Monitoring](https://wiki.postgresql.org/wiki/Lock_Monitoring)
- [pganalyze: xmin horizon](https://pganalyze.com/blog/5mins-postgres-autovacuum-dead-tuples-not-yet-removable-postgres-xmin-horizon)｜[Citus: autovacuum tips](https://www.citusdata.com/blog/2022/07/28/debugging-postgres-autovacuum-problems-13-tips/)

---

## 2.7 发散思考

1. 为什么 PG 的 RR 能防幻读但仍有序列化异常？SSI 是怎么做的？
2. 长事务为什么会让整个表膨胀？如何发现 `idle in transaction`？
3. `VACUUM FULL` 为什么不能在线跑？替代方案是什么？
4. 死锁是数据库 bug 吗？怎么从应用侧减少？
5. `SKIP LOCKED` 做队列，worker 崩溃后消息怎么回收？
6. 为什么不要在一次事务里调用外部 HTTP？
7. 行锁、表锁、advisory lock、乐观锁分别适合什么场景？

---

## 本章小结

- 隔离级别与异常矩阵；Serializable 需要重试 `40001`；
- MVCC 是多版本 + 快照；长事务拖住清理；
- 行锁/死锁/超时/SKIP LOCKED；事务短小、统一顺序；
- 队列用 SKIP LOCKED + 租约 + 重试。
