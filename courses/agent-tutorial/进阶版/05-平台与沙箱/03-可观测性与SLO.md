# 第 3 章 可观测性与 SLO

> 模块：05-平台与沙箱  
> 对应项目：V4 平台与沙箱  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`lib/trace.py`、`/api/traces`、`/metrics`）  
> 配套 demo：[demo/trace_demo.py](demo/trace_demo.py)  
> 预计时间：3 小时

---

## 3.1 线上问题卡片

用户反馈「今天小云特别慢」。

你打开监控：

- 网关 p99 800ms，看起来正常；
- Agent 服务 p99 2.1s；
- 上游供应商状态页显示正常；
- 日志里全是 `INFO`，没有 trace id；
- 用户那条请求经过了网关、队列、Worker、沙箱、上游，谁也不知道慢在哪一段；
- 也不知道是哪个租户、哪个模型、哪次工具调用导致的。

**你有一堆指标，但没有可观测性。**

---

## 3.2 可观测性的五个信号

| 信号 | 作用 | 例子 |
| --- | --- | --- |
| Metrics | 聚合趋势/告警 | RPS、错误率、p99、队列深度、token/成本 |
| Logs | 事件细节 | 错误栈、慢请求、审计 |
| Traces | 跨组件调用链 | gateway → upstream → queue → worker → sandbox |
| Profiles | 资源热点 | CPU/内存 profile |
| Events/Dumps | 瞬时状态 | OOM dump、配置变更、快照 |

原则：**用 SLO 驱动告警**，不要所有指标都告警。

---

## 3.3 OpenTelemetry 与 GenAI 语义约定

- OpenTelemetry 统一 traces/metrics/logs 的 API/SDK/Collector；
- GenAI 语义约定已迁到独立仓库 `semantic-conventions-genai`；
- 覆盖模型调用、token 指标、agent span、MCP 等，但仍处于 Development，字段可能变；
- 实践：在网关/Collector 做字段归一化，给版本打 tag，避免被某个字段绑定。

### 关键 span 设计

一次用户请求建议形成父子关系：

```
request (trace_id)
 ├─ gateway.receive
 ├─ auth / quota
 ├─ upstream.request
 │    └─ llm.first_token (TTFT)
 ├─ run.start
 │    ├─ agent.step
 │    ├─ tool.call
 │    └─ sandbox.exec
 ├─ billing.settle
 └─ response.end
```

关联键：

- `trace_id`、`request_id`、`tenant_id`、`session_id`、`run_id`、`agent_id`、`tool_call_id`；
- 队列消息、checkpoint、日志、审计事件都带这些键，才能跨异步边界串起来；
- 注意高基数标签（`request_id` 不应作为 Prometheus label；放 trace/log）。

### 敏感数据

- Prompt/响应可能含 PII/密钥；
- trace 属性默认不要记录完整 prompt/response；
- 如需记录，先脱敏/采样/加密；
- 多 exporter 并行时，某个 processor 脱敏不保证其他 exporter 不收到原文（OpenAI Agents SDK tracing 文档特别提醒）；可靠的脱敏应在单一应用自有 exporter 前完成。

---

## 3.4 指标清单

| 层 | 指标 |
| --- | --- |
| 网关 | RPS、错误率、p50/p95/p99、TTFT、429/5xx、上游放大倍数、连接池使用率 |
| 限流 | 各维度拒绝数、Redis 延迟、超发量 |
| 计费 | 账实差、预扣未释放、重复扣费、每 1K 请求成本 |
| 编排 | run 成功率/状态分布、step 耗时、checkpoint 大小、取消传播延迟、重复副作用 |
| 队列 | 深度、consumer lag、重投、DLQ、处理时长 |
| 沙箱 | 冷启动、运行时长、OOM/kill、配额触顶、孤儿清理 |
| 租户 | 每租户 RPS/错误率/成本/配额使用 |

---

## 3.5 SLO 与错误预算

```
SLI = 成功请求数 / 总请求数
SLO = 99.9% / 30 天
错误预算 = 0.1% ≈ 43 分钟/月
```

告警建议：

- 用 **burn rate**（错误预算消耗速率）多窗口告警（如 5m+1h），不要只看瞬时错误率；
- 预算耗尽时冻结非紧急发布；
- 告警要带 runbook 和负责人；
- 区分「用户可感知」和「内部指标」。

---

## 3.6 评测与可观测性的闭环

- 线上失败样本沉淀到离线评测集；
- 离线评测（数据集、LLM-as-judge、规则断言）在 CI/发布前跑；
- 线上评估（采样、人工标注、A/B）持续校准；
- 工具：Langfuse、Phoenix、LangSmith、DeepEval/Ragas 等；
- 指标：成功率、`pass^k`、工具准确率、每成功任务成本、p95 延迟；
- 评测结果与 trace 关联，能回放失败。

---

## 3.7 实验

1. 给 `mini_gateway` + `mini_orchestrator` 加请求 ID/trace ID，把日志串起来；
2. 定义 3 个 SLI（可用性、TTFT、流成功率）和 SLO，写告警规则草案；
3. 模拟 30 分钟故障，计算错误预算消耗；
4. 构造一条跨网关→队列→Worker→沙箱的 trace（可先用 JSON 日志模拟父子 span）；
5. 设计脱敏方案：哪些字段进 trace，哪些进日志，哪些绝不记录；
6. 用 10 个失败样本做一个离线评测集，接入一个回归脚本。

---

## 3.8 发散思考

1. 如果只能留一个指标排查「慢」，你留什么？为什么不是 p50？
2. 可观测性数据和用户隐私冲突时，怎么取舍？抽样、脱敏还是只存摘要？
3. OTel GenAI 语义约定还没稳定，你会直接依赖它还是做一层归一化？
4. 网关的 trace 和队列 worker 的 trace 怎么关联？跨消息队列的 context propagation 要传什么？
5. 错误预算耗尽但业务紧急发布，你怎么处理例外？
6. LLM-as-judge 评测的成本/偏差怎么控制？能替代人工吗？
7. 如果 trace 采样率只有 1%，怎么保证能抓到长尾故障？
8. 你如何证明「评测集」代表了真实线上流量？

---

## 本章小结

- 可观测性 = 从外部输出推断内部状态，不是装一个监控盘；
- 统一 trace/request/tenant/session/run/tool_call 关联键，跨异步边界传播；
- Prompt/响应可能含敏感数据，默认不记录，脱敏要在 exporter 前；
- SLO/错误预算驱动告警与发布；
- 评测与观测闭环：线上失败 → 离线回归 → 发布门禁。
