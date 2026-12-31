# 04 治理与风险

> 目标：让 AI 在组织里“放得开、管得住”。不是发一纸禁令，而是把数据分级、使用规范、人审审批、审计、供应商与成本治理做成可执行的流程。

## 章节

| 章 | 标题 | 核心问题 | 产出 |
| --- | --- | --- | --- |
| 1 | [AI 使用规范与数据分级](01-AI使用规范与数据分级.md) | 什么能用、什么不能用、什么要审批 | 一页团队 AI 使用规范 |
| 2 | [影子 AI、幻觉、安全与合规](02-影子AI幻觉安全与合规.md) | 员工自带工具、错误输出、泄露与合规 | 影子 AI 风险清单 + 纠偏流程 |
| 3 | [供应商、成本与锁定](03-供应商成本与锁定.md) | 怎么选、怎么谈、怎么算成本、怎么退出 | 供应商评估表 + 成本模型 |
| 4 | [人机分工与责任边界](04-人机分工与责任边界.md) | 谁决定、谁审批、谁负责、怎么留痕 | 人机分工/RACI 表 |

## 治理原则

1. **默认允许合规工具，默认禁止未批准工具**：先给可用替代品，再谈禁止；
2. **数据分级先于工具选型**：不清楚数据边界，不上线；
3. **风险分级审批**：低风险自助、中风险审批、高风险人审+留痕；
4. **责任不外包给模型/供应商**：签字的人负责；
5. **可追溯、可撤回、可审计**；
6. **持续治理**：模型/知识/权限/成本定期复核。

## 深入阅读

- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)｜[ISO/IEC 42001](https://www.iso.org/standard/42001)
- [UK Government Generative AI Framework](https://www.gov.uk/government/publications/generative-ai-framework-for-hmg/generative-ai-framework-for-hmg-html)｜[AI Playbook](https://www.gov.uk/government/publications/ai-playbook-for-the-uk-government/artificial-intelligence-playbook-for-the-uk-government-html)
- [Microsoft Work Trend Index 2024](https://www.microsoft.com/en-us/worklab/work-trend-index/ai-at-work-is-here-now-comes-the-hard-part)｜[BCG AI at Work](https://www.bcg.com/publications/2024/ai-at-work-friend-foe)

## 发散思考

1. 如果员工已经在用外部 AI，你选择“禁”还是“给替代品”？为什么？
2. 你的团队里，哪些数据“绝对不能出门”？谁有权判定？
3. 供应商说“我们不用你的数据训练”，你要什么证据？
4. 当 AI 出错造成客户损失，责任链怎么划分？
