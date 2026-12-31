# 第 3 章 PostgreSQL 复制、备份与运维

> 模块：09-数据库与中间件  
> 预计时间：3 小时  
> 配套 SQL：[demo/postgres_labs.sql](demo/postgres_labs.sql)

---

## 3.1 线上问题卡片

- 主库宕机，从库提升后发现丢了最近 30 秒订单（异步复制）；
- 从库读延迟 5 秒，用户「刚保存就看不到」；
- 备份每天都在跑，真恢复时发现恢复不出来；
- 应用连接数暴涨，数据库 `max_connections=100` 被打满；
- 慢查询没有记录，只能靠猜。

**数据库运维的核心是：RPO/RTO、连接、慢查询、安全与观测。**

---

## 3.2 复制：物理 vs 逻辑

- **物理流复制**：基于 WAL，整库；主库写、备库回放；默认异步；
- **逻辑复制**：按表/发布订阅；需要 replica identity（主键）；不复制 DDL；可跨版本/部分表；
- PG 19：`wal_level=replica` 时可按需自动启用逻辑复制；`WAIT FOR LSN` 支持读己之写。

主库：

```sql
SELECT application_name, state, sync_state,
  pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS replay_lag_bytes,
  write_lag, flush_lag, replay_lag
FROM pg_stat_replication;
SELECT slot_name, active, wal_status,
  pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained
FROM pg_replication_slots;
```

从库：

```sql
SELECT pg_is_in_recovery(), pg_last_wal_replay_lsn(),
  now() - pg_last_xact_replay_timestamp() AS replay_delay;
```

坑：把从库当强一致读；槽无 `max_slot_wal_keep_size` 写满磁盘；`hot_standby_feedback` 拖住主库清理；逻辑复制无主键冲突。

---

## 3.3 备份与 PITR

- `pg_dump` 逻辑备份：不能做时间点恢复；
- `pg_basebackup` + WAL 归档 + `restore_command` + 恢复目标 = PITR；
- PG 17+ 支持增量基础备份/`pg_combinebackup`；PG 18+ 默认 data checksums；
- 归档失败会导致 WAL 堆积；恢复目标不能早于备份起点；
- 备份要异地/离线、加密，并**定期演练恢复**。

```bash
pg_dump -Fc -d app -f app.dump
pg_basebackup -D /backup/base -Fp -Xs -P
SELECT archived_count, failed_count, last_failed_wal FROM pg_stat_archiver;
```

---

## 3.4 PgBouncer 与连接治理

- PG 每连接一个后端进程；大量短连接成本高；
- PgBouncer 池模式：session / transaction / statement；
- **事务池不兼容**：会话级 `SET`、`LISTEN`、`WITH HOLD` 游标、会话级 advisory lock、SQL 级 `PREPARE/DEALLOCATE`；
- 协议级 prepared statements 需 `max_prepared_statements > 0`；
- 监控 `cl_waiting`、`sv_active`、`maxwait`。

```ini
[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 20
max_prepared_statements = 200
```

```sql
SELECT state, wait_event_type, wait_event, count(*) FROM pg_stat_activity
GROUP BY 1,2,3;
```

---

## 3.5 常用参数（PG 19 默认值要校对）

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `shared_buffers` | 128MB | 专用服务器可从内存 25% 起，>40% 未必更好 |
| `work_mem` | 4MB | 每查询每节点上限，盲目全局调大易 OOM |
| `maintenance_work_mem` | 64MB | 建索引/VACUUM |
| `effective_cache_size` | 4GB | 只影响估算，不分配内存 |
| `max_connections` | 100 | 用连接池，不要盲目加 |
| `wal_level` | replica | 复制级别 |
| `max_wal_size` | 1GB | 软限制；过小频繁 checkpoint，过大恢复慢 |
| `random_page_cost` | 4.0 | SSD 需按基准调整 |
| `jit` | off（PG19） | 别照搬旧版默认 |
| `io_method` | worker（PG19） | 新版本 AIO |

用 `pg_settings` 查实际值，不要背旧教程。

---

## 3.6 安全：角色、RLS、TLS

- 应用禁止用超级用户/表 owner；最小权限角色；
- RLS：`ENABLE` + `FORCE ROW LEVEL SECURITY`（owner 默认绕过）；
- 策略用 `current_setting('app.tenant_id', true)`，配合 `SET LOCAL`（事务池兼容）；
- `SECURITY DEFINER` 固定 `search_path`；
- `pg_hba.conf` 最小化、`hostssl`、`sslmode=verify-full`。

```sql
ALTER TABLE tenant_docs ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenant_docs FORCE ROW LEVEL SECURITY;
CREATE POLICY p ON tenant_docs TO app_rw
  USING (tenant_id = current_setting('app.tenant_id', true)::int)
  WITH CHECK (tenant_id = current_setting('app.tenant_id', true)::int);
```

---

## 3.7 观测：pg_stat_statements

```sql
CREATE EXTENSION pg_stat_statements;
SELECT queryid, calls, round(total_exec_time::numeric,1) total_ms,
       round(mean_exec_time::numeric,2) mean_ms, left(query,80)
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 20;
```

配合：`pg_stat_activity`（长事务/等待事件）、`pg_stat_database`（deadlocks/temp files）、日志 `log_min_duration_statement`、`log_lock_waits`。

`pgvector`：向量列 + HNSW/IVFFlat 近似索引；注意维度上限、过滤后召回、索引构建成本。

---

## 3.8 动手实验

1. 写一份 RTO/RPO 方案：备份频率、WAL 归档、异地、恢复演练步骤；
2. 主备环境下暂停回放，观察从库延迟与 `WAIT FOR LSN`；
3. 配 PgBouncer 事务池，对比直连与池化的连接数/延迟；
4. 用 RLS 建多租户表，用应用角色测试越权被拒；
5. 用 `pg_stat_statements` 找 Top SQL 并优化一条。

---

## 3.9 深入阅读

- [PG 19: Warm Standby](https://www.postgresql.org/docs/19/warm-standby.html)｜[Logical Replication](https://www.postgresql.org/docs/19/logical-replication.html)｜[Backup](https://www.postgresql.org/docs/19/backup.html)｜[Continuous Archiving/PITR](https://www.postgresql.org/docs/19/continuous-archiving.html)
- [pg_stat_statements](https://www.postgresql.org/docs/19/pgstatstatements.html)｜[RLS](https://www.postgresql.org/docs/19/ddl-rowsecurity.html)｜[Runtime Config](https://www.postgresql.org/docs/19/runtime-config-resource.html)
- [PgBouncer](https://www.pgbouncer.org/features.html)｜[pgBackRest](https://pgbackrest.org/)｜[Patroni](https://patroni.readthedocs.io/)｜[pgvector](https://github.com/pgvector/pgvector)

---

## 3.10 发散思考

1. 异步复制的 RPO 是多少？`WAIT` 或同步复制能保证不丢吗？代价？
2. 从库延迟时如何实现读己之写？`WAIT FOR LSN` 的代价是什么？
3. `pg_dump` 和 PITR 的区别？什么时候需要哪种？
4. 备份成功但恢复失败，怎么入场验证？恢复演练要测什么？
5. PgBouncer 事务池为什么会破坏会话状态？如何规避？
6. `work_mem` 调大为什么可能 OOM？怎么按查询评估？
7. RLS 能替代应用层租户过滤吗？owner/超级用户为什么绕过？
8. 你如何证明一次慢查询优化是有效的（指标/计划/压测）？

---

## 本章小结

- 复制有异步丢写窗口；逻辑复制需 replica identity；
- PITR = 基础备份 + WAL + 恢复目标；备份必须演练；
- PgBouncer 治理连接，注意事务池限制；
- 参数看实际版本；安全用最小权限 + RLS + TLS；观测靠 pg_stat_statements。
