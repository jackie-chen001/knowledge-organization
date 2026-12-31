# 01 架构基础

> 对应项目版本：**V0 基线**  
> 实测基线：[../小云平台/results/baseline_local.md](../小云平台/results/baseline_local.md)  
> 目标：从「写功能」切换到「对系统负责」——先学会定义问题、写约束、量基线。

## 学完能做什么

- 把一个业务需求翻译成质量属性场景、SLO 和容量假设；
- 画出 C4 Context/Container 图，标注数据所有权与信任边界；
- 写出第一份 ADR（有备选方案、代价、触发重评条件）；
- 用 mock 上游 + k6 跑出 V0 的基线数据（p50/p95/p99、TTFT、错误率）。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [从功能到架构](01-从功能到架构.md) | 需求与约束、质量属性场景、SLI/SLO/错误预算、容量估算、C4、ADR | 写 `小云平台` 架构愿景、约束清单、3-5 个质量属性场景、SLO v0、ADR-000 |
| 2 | [基线压测与容量](02-基线压测与容量.md) | V0 盘点；mock 上游；k6 `constant-arrival-rate`；基线指标；开环/闭环压测与 coordinated omission | 跑出 V0 基线报告；写容量假设与敏感性分析 |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 基线压测脚本 | [demo/baseline_load.js](demo/baseline_load.js) | k6 恒定到达率压测网关，采集 p95/p99 与错误率 |
| Demo 说明 | [demo/README.md](demo/README.md) | 如何配合 02 模块的 mock 上游与迷你网关运行 |

## 原始项目 / 参考地址

- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)｜[SRE Workbook](https://sre.google/workbook/table-of-contents/)：SLO、错误预算、过载处理、postmortem
- [SRE Workbook: NALSD](https://sre.google/workbook/non-abstract-design/)：从需求到资源估算的迭代方法
- [AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)：超时、重试与抖动、负载削减、幂等
- [Azure Cloud Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)｜[Antipatterns](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/)
- [C4 Model](https://c4model.com/)｜[ADR](https://adr.github.io/)｜[Azure ADR 指南](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)
- [Google 设计文档文化](https://www.industrialempathy.com/posts/design-docs-at-google/)
- [Designing Data-Intensive Applications](https://dataintensive.net/)：可靠、可扩展、可维护
- [FinOps Framework](https://www.finops.org/framework/)：成本作为架构质量属性

## 发散思考

1. 如果老板只给「支持 1000 并发」这一句话，你会追问哪 5 个问题才能变成可测的 SLO？
2. 小云平台早期只有 10 个用户，你会先做网关还是先做沙箱？为什么？什么信号出现时再补？
3. 如果只能在「低延迟」和「省成本」之间选一个作为第一优先级，你的选择会怎样改变架构？
4. 一个没有监控的系统和有一个漂亮仪表盘但没人看的系统，哪个更危险？如何让 SLO 真的驱动决策？
5. 你所在团队过去哪一次故障本可以通过「需求阶段的一个约束」避免？补写成质量属性场景。
6. 如果容量估算是错的（差 10 倍），你的架构里哪个部分最先崩？如何设计成可以渐进扩容？

## 完成标准

- 能不看资料讲清：SLI、SLO、错误预算、TTFT、p99、Little's Law 的关系；
- 基线报告包含可复现命令、原始数据、假设与限制；
- ADR-000 至少写了两个备选方案，并说明为什么没选另一个。
