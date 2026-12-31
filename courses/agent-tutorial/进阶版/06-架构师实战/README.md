# 06 架构师实战

> 对应项目版本：**V5 生产化**  
> 目标：从「能实现」走到「能对结果负责、能带评审、能持续演进」。

## 学完能做什么

- 设计并执行压测，找到吞吐-延迟拐点和瓶颈，解释 p99 与 coordinated omission；
- 写出威胁模型，做一次注入/越权/外泄红队，并提出可验证的防护；
- 建立成本模型与预算熔断，说出每 1K 请求成本与优化取舍；
- 组织一次故障演练（Game Day）并产出无责 postmortem；
- 主持一次架构评审，用 ADR、压测、trace 和复盘证据回应质疑。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [压测、尾延迟与性能工程](01-压测尾延迟与性能工程.md) | Little's Law、开环/闭环压测、coordinated omission、连接池、事件循环阻塞、队列模型、瓶颈定位、容量模型 | 用 k6 `constant-arrival-rate` 压网关；找到拐点；修一个瓶颈；前后对比 |
| 2 | [安全、成本与风险架构](02-安全成本与风险架构.md) | OWASP LLM Top 10、威胁建模、prompt injection、沙箱/出口/密钥、供应链；成本模型、路由/缓存/批处理、预算熔断、License 风险 | 威胁模型；跨租户/注入/外泄红队；每 1K 请求成本；3 个成本优化方案与取舍 |
| 3 | [可靠性与演进](03-可靠性与演进.md) | 故障模式、降级、混沌（Toxiproxy）、Game Day、无责 postmortem、ADR、迁移/Strangler、fitness function、架构评审 | 毕业设计：架构评审 + 压测/故障演练 + postmortem + ADR 作品集 |

## Demo / 模板

| 文件 | 路径 | 用途 |
| --- | --- | --- |
| 压测脚本 | [../01-架构基础/demo/baseline_load.js](../01-架构基础/demo/baseline_load.js) | 复用为压测基线，改 rate/VU 找拐点 |
| 故障演练场景 | [demo/chaos_scenarios.md](demo/chaos_scenarios.md) | Redis 宕机、上游 429、SSE 断流、Worker 被杀等演练清单 |
| Toxiproxy 命令 | [demo/toxiproxy_setup.md](demo/toxiproxy_setup.md) | 本地延迟/断连/限速故障注入准备 |
| 复盘/ADR 模板 | [../00-课程说明/02-学习方法与章节模板.md](../00-课程说明/02-学习方法与章节模板.md) | 统一文档格式 |

## 原始项目 / 参考地址

- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)｜[SRE Workbook](https://sre.google/workbook/table-of-contents/)：SLO、错误预算、过载、postmortem、NALSD
- [The Tail at Scale](https://research.google/pubs/the-tail-at-scale/)：尾延迟与 hedged requests
- [AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)：超时/重试/抖动、load shedding、队列背压
- [Principles of Chaos Engineering](https://principlesofchaos.org/)
- [k6](https://github.com/grafana/k6)｜[Locust](https://github.com/locustio/locust)｜[wrk2](https://github.com/giltene/wrk2)
- [Toxiproxy](https://github.com/Shopify/toxiproxy)｜[Pumba](https://github.com/alexei-led/pumba)｜[Chaos Mesh](https://github.com/chaos-mesh/chaos-mesh)
- [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)｜[OWASP Agentic AI Threats & Mitigations](https://genai.owasp.org/resource/agentic-ai-threats-and-mitigations/)
- [FinOps Framework](https://www.finops.org/framework/)
- [CNCF Observability Whitepaper](https://github.com/cncf/tag-observability/blob/main/whitepaper.md)
- [CAP Twelve Years Later](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/)
- [C4 Model](https://c4model.com/)｜[ADR](https://adr.github.io/)
- [Designing Data-Intensive Applications](https://dataintensive.net/)
- [Martin Fowler: Architecture](https://martinfowler.com/architecture/)

## 发散思考

1. 你的系统 p50 很好但 p99 很差，用户体感会怎样？你会先查哪五个地方？
2. 压测工具用固定并发还是固定到达率？为什么固定并发可能低估尾延迟？
3. 如果 p99 由少数慢查询/GC/连接池等待造成，你会选择「优化慢请求」还是「hedged request」？各自风险？
4. 安全投入是成本，你如何向老板解释「为什么这个威胁值得修、那个不值得」？
5. 模型降级/路由能省钱，但质量也会降；你怎么把质量变化变成可观测、可回滚的指标？
6. 错误预算耗尽时，你会冻结发布吗？如果业务催得很急，你的例外流程是什么？
7. 一个单体平台什么时候该拆服务？拆早了和拆晚了分别有什么代价？
8. 如果你只能给团队留一份文档，你会留架构图、ADR、runbook 还是 postmortem？为什么？
9. 架构评审时有人问「为什么不用 Kafka/Redis Cluster/K8s」，你如何用约束和证据而不是偏好回答？

## 完成标准

- 能拿出一份包含假设、公式、原始数据的容量/成本报告；
- 能主持一次 game day，产出至少 2 份 postmortem 并有改进闭环；
- 能完成一次 30 分钟架构评审，所有结论都能追溯到 ADR/实验/trace。
