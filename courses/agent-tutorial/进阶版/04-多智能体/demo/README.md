# 04 多智能体 Demo

纯 Python 标准库。

## 文件

- `mini_orchestrator.py`：迷你持久化编排引擎，演示 Run / State / Node / Tool / Checkpoint / Interrupt / 幂等。

## 运行

```bash
cd 进阶版/04-多智能体/demo
python3 mini_orchestrator.py
```

## 观察点

1. **审批暂停**：`approve` 节点返回 `pause`，Run 状态变为 `paused`，pending 里带问题；`resume(..., approved=True)` 后继续执行到 `succeeded`。
2. **崩溃恢复**：Demo 2 在 `research` 节点调用工具（产生副作用）后、保存下一个 checkpoint 前抛出异常。恢复时节点从头重跑，但工具通过幂等键命中缓存：
   - 崩溃后 `side_effects(search)=1`
   - 恢复后仍然 `side_effects(search)=1`
3. **状态与步骤**：`runs` 表保存 status/state/step/pending；每次节点结束推进 step 并写 checkpoint。

## 动手实验

1. 把 `resume(run2)` 里的幂等键去掉（或每次生成新 key），观察 `side_effects(search)` 变成 2。
2. 把 `approve` 节点的 pending 改成“需要人工填写参数”，恢复时传入参数并校验。
3. 加一个 `cancel(run_id)`：取消后状态应为 `cancelled`，已发生的工具副作用怎么补偿？
4. 同时启动两个 `resume` 对同一 run：不锁会怎样？加数据库 CAS/租约后再试。
5. 把 `nodes` 从线性列表改成带条件分支的图（如 `if state["note"]`），实现一个最小状态图。
6. 接入一个真实的 mock LLM（02 模块的 `mock_upstream.py`），把 `plan`/`finalize` 里的假文本换成模型调用，观察失败/超时如何重试。

## 对应框架源码

- [LangGraph](https://github.com/langchain-ai/langgraph)：checkpoint / interrupt / double-texting
- [OpenAI Agents SDK](https://github.com/openai/openai-agents-python)：RunState / sessions / HITL
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)：WorkflowCheckpoint / FileCheckpointStorage
- [Google ADK](https://github.com/google/adk-python)：SessionService / per-session lock
- [Temporal](https://github.com/temporalio/temporal)：Event History / 确定性重放

## 没做完的部分

- 真实多 Agent handoff / supervisor / map-reduce 拓扑；
- 跨 Agent prompt injection 红队；
- 预算硬上限与取消传播；
- 完整事件日志回放与版本迁移。
