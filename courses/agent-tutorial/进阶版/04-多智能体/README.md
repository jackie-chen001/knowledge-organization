# 04 多智能体与编排

> 对应项目版本：**V3 多智能体编排**  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`lib/engine.py` + `/api/agent-runs`；HITL/checkpoint/幂等工具）  
> 目标：先判断「什么时候值得多 Agent」，再实现一个可恢复、可取消、可审计的迷你编排引擎。

## 学完能做什么

- 用证据判断单 Agent + 工具、确定性 workflow、多 Agent 的边界；
- 实现 `Run / Agent / Node / Edge / State / Tool / Checkpoint / Interrupt / RuntimePolicy` 九个核心抽象；
- 处理同一会话并发、checkpoint 恢复、HITL 重复副作用、子 Agent 超时/取消；
- 为多 Agent 设计预算硬上限、工具能力令牌、跨 Agent 注入防护与评测。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [多智能体边界与模式](01-多智能体边界与模式.md) | 单 Agent+工具 vs workflow vs 多 Agent；supervisor/swarm/graph/map-reduce/debate；上下文契约；MAST 失败模式；成本拐点 | 同一组任务对比单 Agent、Supervisor、Map-Reduce；记录成功率/token/p95/重复调用；写 ADR |
| 2 | [迷你编排引擎](02-迷你编排引擎.md) | 9 个核心抽象；事件日志/确定性重放；HITL；持久化执行；对照 LangGraph / OpenAI Agents SDK / MAF / ADK / Temporal | 实现引擎；审批/崩溃后恢复；对照框架源码 |
| 3 | [并发、安全与评测](03-并发安全与评测.md) | 同会话串行化、fan-out/merge、取消/截止时间传播、预算硬上限、能力令牌、跨 Agent prompt injection、评测（pass^k、成本、轨迹） | 并发发言、子 Agent 超时/迟到、审批恢复重复副作用、注入红队、预算超支 |

## 先记住两个数字

- Anthropic 的生产多 Agent 研究系统：在广度研究任务上相对单 Agent 提升约 **90.2%**，但 token 消耗约为普通对话的 **15 倍**；**不要默认多 Agent**。
- MAST 对 7 个多 Agent 系统的 1,642 条 trace 分析：失败率 **41%–86.7%**，多数来自系统设计（上下文契约、终止条件、验证缺失），不是单纯模型能力。

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 迷你编排引擎 | [demo/mini_orchestrator.py](demo/mini_orchestrator.py) | 纯标准库演示 Run/State/Node/Checkpoint/Interrupt/幂等工具 |
| Demo 说明 | [demo/README.md](demo/README.md) | 运行方式与观察点 |

快速开始：

```bash
cd 进阶版/04-多智能体/demo
python3 mini_orchestrator.py
```

## 原始项目 / 参考地址

### 框架与运行时

- **LangGraph**：<https://github.com/langchain-ai/langgraph>｜[Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)、[Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)、[Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)、[Double Texting](https://docs.langchain.com/langgraph-platform/double-texting)
- **OpenAI Agents SDK**：<https://github.com/openai/openai-agents-python>｜[Running Agents](https://openai.github.io/openai-agents-python/running_agents/)、[Sessions](https://openai.github.io/openai-agents-python/sessions/)、[HITL](https://openai.github.io/openai-agents-python/human_in_the_loop/)、[Guardrails](https://openai.github.io/openai-agents-python/guardrails/)
- **Microsoft Agent Framework**：<https://github.com/microsoft/agent-framework>｜[Checkpoints](https://learn.microsoft.com/en-us/agent-framework/workflows/checkpoints)、[HITL](https://learn.microsoft.com/en-us/agent-framework/workflows/human-in-the-loop)
- **Google ADK**：<https://github.com/google/adk-python>｜[Sessions/State](https://adk.dev/sessions/state/)
- **Temporal**：<https://github.com/temporalio/temporal>｜[Workflow Execution](https://docs.temporal.io/workflow-execution)、[Cancellation](https://docs.temporal.io/develop/python/cancellation)
- **Claude Agent SDK**：<https://code.claude.com/docs/en/agent-sdk/overview>｜Subagents、Sessions、Agent Loop、Permissions
- **CrewAI**：<https://github.com/crewAIInc/crewAI>（Flows / `@persist` / `@human_feedback`；issue #3847）
- **AutoGen**：<https://github.com/microsoft/autogen>（已归档，作历史案例，不推荐新项目）

### 论文与工程博客

- [Anthropic: Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Cognition: Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents)
- [MAST: Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/html/2503.13657v3)
- [Prompt Infection](https://arxiv.org/abs/2410.07283)、[CaMeL](https://arxiv.org/abs/2503.18813)、[AgentDojo](https://arxiv.org/abs/2406.13352)
- [Agent-as-a-Judge](https://arxiv.org/abs/2410.10934)、[τ-bench](https://arxiv.org/abs/2406.12045)、[AI Agents That Matter](https://arxiv.org/abs/2407.01502)

## 发散思考

1. 你现在的业务里，哪些任务真的需要并行子 Agent？哪些只是「看起来高级」？用 token 成本和延迟算一笔账。
2. 多 Agent 之间应该共享完整上下文、摘要还是只传结构化结果？各自在什么任务上更好？
3. 如果 handoff 后子 Agent 丢了一半上下文，你会在协议里强制传什么字段？
4. 同一个会话并发两条消息，LangGraph 的 enqueue/reject/interrupt/rollback 你会选哪个？为什么？
5. checkpoint 恢复时节点从头重跑，怎么保证邮件/扣款/写库不会重复？幂等键放在哪一层？
6. 如果一个子 Agent 被恶意网页注入，要求它把另一个 Agent 的私有数据发出去，你的授权边界怎么拦？
7. 预算硬上限应该按租户、会话还是任务树？超限时是停掉全部子 Agent 还是返回部分结果？
8. 多 Agent 评测除了「最终答案对不对」，还应该看哪些过程指标？如果只看最终答案会漏掉什么？

## 完成标准

- 能说明自己项目的默认拓扑为什么是单 Agent/工作流/多 Agent；
- 引擎能演示：暂停、审批、恢复、取消、重复投递不产生重复副作用；
- 能拿出一次多 Agent 失败分析（对照 MAST 或自己的失败分类）。
