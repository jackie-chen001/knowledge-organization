# 第 1 章 PostgreSQL 索引与执行计划

> 模块：09-数据库与中间件  
> 预计时间：3 小时  
> 配套 demo：[demo/sqlite_index_demo.py](demo/sqlite_index_demo.py)、[demo/postgres_labs.sql](demo/postgres_labs.sql)

---

## 1.1 线上问题卡片

一个订单列表接口，数据 200 万行，查询：

```sql
SELECT * FROM orders WHERE tenant_id = 42 ORDER BY created_at DESC LIMIT 20;
```

上线后 p99 从 50ms 涨到 4s。你加了一个 `(created_at)` 单列索引，有时走有时不走；看 `EXPLAIN` 只看到 cost，不知道实际扫描了多少行。

**先读执行计划，再谈加索引。**

---

## 1.2 索引类型速览

| 类型 | 适合 | 不适合 / 注意 |
| --- | --- | --- |
| B-tree（默认） | 等值、范围、排序、`LIKE 'foo%'` | 低选择性单列收益小；`LIKE '%bar'` 不走 |
| Hash | 仅等值 | 不支持范围/排序 |
| GIN | 数组、JSONB、tsvector、trgm | 写放大；不支持 index-only scan |
| GiST | 范围/几何/全文/KNN、排除约束 | 需理解 opclass |
| BRIN | 与物理顺序强相关的列（时间追加表） | 数据无序时效果差；块级摘要 |

```sql
CREATE INDEX idx_orders_payload_gin ON orders USING gin (payload jsonb_path_ops);
CREATE INDEX idx_orders_created_brin ON orders USING brin (created_at) WITH (pages_per_range = 32);
```

---

## 1.3 复合索引与最左前缀

```sql
CREATE INDEX idx_orders_tenant_created ON orders (tenant_id, created_at DESC);
```

- `tenant_id = ?`、`tenant_id = ? AND created_at > ?`、`ORDER BY created_at` 可走；
- 只查 `created_at` 通常不走（跳过前导列）；
- 等值列在前、范围/排序列在后；
- 覆盖索引 `INCLUDE (amount)` 可避免回表，但索引更大。

```sql
CREATE INDEX idx_orders_tenant_created_inc
ON orders (tenant_id, created_at DESC) INCLUDE (amount);
```

部分索引：只索引常用子集。

```sql
CREATE INDEX idx_orders_open
ON orders (tenant_id, created_at DESC) WHERE status = 'open';
```

表达式索引：

```sql
CREATE INDEX idx_orders_lower_email ON orders (lower(email));
-- 查询也必须写 lower(email)，否则不匹配
```

---

## 1.4 EXPLAIN / EXPLAIN ANALYZE

```sql
EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT c.name, o.id, o.amount
FROM orders o JOIN customers c ON c.id = o.customer_id
WHERE o.tenant_id = 42 AND o.created_at >= now() - interval '1 day'
ORDER BY o.created_at DESC LIMIT 20;
```

看什么：

1. 节点类型：Seq Scan / Index Scan / Bitmap Heap Scan / Index Only Scan / Hash Join / Nested Loop；
2. **估算行数 vs 实际行数**（差距大 → 统计信息或相关性问题）；
3. `loops`、`Buffers: shared hit/read`、`Sort`、`Batches`（Hash Join 溢出）；
4. `Execution Time`；
5. 不要只看 cost；`EXPLAIN ANALYZE` 会真实执行，DML 要 `BEGIN; ...; ROLLBACK;`。

统计信息：

```sql
SELECT attname, n_distinct, null_frac, most_common_vals
FROM pg_stats WHERE tablename = 'orders';
CREATE STATISTICS st_orders_tenant_status (dependencies, ndistinct)
ON tenant_id, status FROM orders;
ANALYZE orders;
```

N+1：同一归一化 SQL 的 `calls` 极高，常来自 ORM 循环查关联。

---

## 1.5 动手实验

1. 运行 `python3 demo/sqlite_index_demo.py`：对比建索引前后 `EXPLAIN QUERY PLAN` 从 `SCAN` 到 `SEARCH`；
2. 在 PG 中（或 SQLite 类比）造 20-50 万行，比较单列/联合/部分/覆盖索引的计划与耗时；
3. 用 `pg_stat_statements` 找总耗时最高的 10 条 SQL；
4. 对一条慢查询写优化报告：原 SQL、计划、改动、前后 p95、索引大小。

---

## 1.6 深入阅读

- [PostgreSQL 19: Indexes](https://www.postgresql.org/docs/19/indexes.html)｜[Index Types](https://www.postgresql.org/docs/19/indexes-types.html)｜[Multicolumn](https://www.postgresql.org/docs/19/indexes-multicolumn.html)｜[Partial](https://www.postgresql.org/docs/19/indexes-partial.html)｜[Expression](https://www.postgresql.org/docs/19/indexes-expressional.html)
- [Using EXPLAIN](https://www.postgresql.org/docs/19/using-explain.html)｜[SQL EXPLAIN](https://www.postgresql.org/docs/19/sql-explain.html)
- [Use The Index, Luke](https://use-the-index-luke.com/)｜[SQLite EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html)｜[MySQL EXPLAIN](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html)

---

## 1.7 发散思考

1. 为什么联合索引 `(a,b,c)` 查 `b=2` 通常不走？什么情况下数据库会做 skip scan？
2. 部分索引的谓词和查询谓词不一致时，为什么用不上？
3. `INCLUDE` 覆盖索引和把列放进联合索引，有什么区别？
4. 索引越多写入越慢，怎么决定加不加？
5. 统计信息过期会怎样？`ANALYZE` 什么时候跑？
6. 为什么不要用 `enable_seqscan=off` 当修复？
7. N+1 在 SQL 日志里长什么样？怎么发现并改写？

---

## 本章小结

- 索引类型按查询模式选；B-tree 复合索引最左前缀；
- 部分/表达式/覆盖索引是常用优化；
- `EXPLAIN (ANALYZE, BUFFERS)` 看实际行数、loops、buffers；
- 统计信息与相关性会影响计划；N+1 是常见隐形杀手。
