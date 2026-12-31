# Agent 架构进阶

> 基础版解决「能写、能跑」；进阶版解决「能设计、能压、能定位、能取舍、能演进」。
> 面向已经完成基础版的开发者。全程基于项目，不背概念、不做面试题。

---

## 贯穿项目：小云平台

延续基础版 `04-项目实战/agent-app` 的单机助手「小云」，逐步演进成：

> **LLM 网关/中转站 + 多智能体编排 + 沙箱执行平台**

```
V0 基础版：单机 FastAPI + 内存会话 + 单 Key + Agent 循环
V1 网关：OpenAI 兼容 + 虚拟 Key/租户 + 限流配额 + Token 计费 + SSE + 回退
V2 并发与状态：Postgres/Redis + 会话锁/租约 + 幂等 + 队列背压 + SSE 续传
V3 多智能体：迷你编排引擎 + checkpoint + HITL + 取消/预算 + 注入防护
V4 平台与沙箱：Docker 隔离基线 + gVisor/Kata/Firecracker 对照 + 多租户 + 观测
V5 架构师实战：压测、混沌、安全、成本、postmortem、架构评审
```

---

## 统一项目：小云平台

零依赖可运行骨架：[小云平台/README.md](小云平台/README.md)  
启动：`cd 小云平台 && python3 platform.py`  
测试：`python3 -m unittest discover -s tests -v`（19 个测试）

它把网关、预扣/结算计费、租户限流、会话租约/fencing、可恢复流、任务队列串成一个可运行项目；各章实验再分别落到对应模块的 demo 和章节里。

## 模块导航

| 模块 | 学什么 | 项目版本 | 入口 |
| --- | --- | --- | --- |
| 00 课程说明 | 怎么学、怎么评估、项目蓝图、参考项目总索引 | — | [00-课程说明](00-课程说明/README.md) |
| 01 架构基础 | 需求约束、SLO、容量估算、C4、ADR、基线压测 | V0 | [01-架构基础](01-架构基础/README.md) |
| 02 LLM 网关与中转站 | 流式 SSE、多租户限流、Token 计量计费、路由/回退/缓存 | V1 | [02-LLM网关](02-LLM网关/README.md) |
| 03 并发与状态 | 持久化会话、锁竞争/租约/fencing、幂等、队列背压、可恢复流 | V2 | [03-并发与状态](03-并发与状态/README.md) |
| 04 多智能体与编排 | 何时用多 Agent、迷你编排引擎、checkpoint/HITL、取消/预算/评测 | V3 | [04-多智能体](04-多智能体/README.md) |
| 05 平台与沙箱 | 沙箱隔离、控制面、多租户、可观测性、SLO 与评测 | V4 | [05-平台与沙箱](05-平台与沙箱/README.md) |
| 06 架构师实战 | 尾延迟与压测、安全/成本、混沌演练、postmortem、架构评审 | V5 | [06-架构师实战](06-架构师实战/README.md) |
| 07 前端工程进阶 | 浏览器渲染、JS 事件循环、框架/渲染模式、Core Web Vitals、Web 安全、测试与可访问性 | — | [07-前端工程进阶](07-前端工程进阶/README.md) |
| 08 后端与系统设计 | API 契约、HTTP/缓存、认证授权与安全、缓存/消息一致性、系统设计方法与经典案例 | — | [08-后端与系统设计](08-后端与系统设计/README.md) |
| 09 数据库与中间件 | PostgreSQL、Redis、Kafka/RabbitMQ/NATS、Docker、Nginx | — | [09-数据库与中间件](09-数据库与中间件/README.md) |
| 10 Linux 与运维 | 进程/信号/cgroup、文件系统、网络排障、性能 60 秒体检、systemd/Shell、SRE 发布事故 | — | [10-Linux与运维](10-Linux与运维/README.md) |
| 11 模型训练与微调 | 训练决策、数据工程、显存/分布式、LoRA/QLoRA、DPO/GRPO、量化/成本/许可 | — | [11-模型训练与微调](11-模型训练与微调/README.md) |

每个模块都包含四类材料：

1. **模块说明 + 章节地图**：这一模块解决什么问题、对应项目哪一版；
2. **可运行 demo**：先复现问题，再修复，再看指标；
3. **原始项目/参考地址**：GitHub 源码、官方文档、生产案例；
4. **发散思考**：没有标准答案，逼你回到自己的系统做取舍。

---

## 首批 demo

| Demo | 路径 | 说明 |
| --- | --- | --- |
| 小云平台统一项目 | [小云平台/README.md](小云平台/README.md) | 零依赖：mock 上游 + 网关 + 编排 + 计费/租约/可恢复流 + Agent run + 沙箱 + trace + 19 个测试 |
| Mock LLM 上游 | [02-LLM网关/demo/mock_upstream.py](02-LLM网关/demo/mock_upstream.py) | 纯标准库，模拟正常/慢响应/429/500/SSE |
| 迷你网关 | [02-LLM网关/demo/mini_gateway.py](02-LLM网关/demo/mini_gateway.py) | SSE 透传、重试与 `Retry-After`、简单租户限流 |
| 并发扣费竞态 | [03-并发与状态/demo/quota_race.py](03-并发与状态/demo/quota_race.py) | 复现超扣，再用条件更新 + 幂等修复 |
| 限流算法对比 | [03-并发与状态/demo/rate_limit_algorithms.py](03-并发与状态/demo/rate_limit_algorithms.py) | 固定窗口 / 令牌桶 / GCRA 模拟 |
| 迷你编排引擎 | [04-多智能体/demo/mini_orchestrator.py](04-多智能体/demo/mini_orchestrator.py) | Run/State/Node/Checkpoint/Interrupt/幂等工具 |
| 沙箱执行器 | [05-平台与沙箱/demo/sandbox_runner.py](05-平台与沙箱/demo/sandbox_runner.py) | Docker 配额/无网/只读/超时回收（需本机 Docker） |
| 基线压测脚本 | [01-架构基础/demo/baseline_load.js](01-架构基础/demo/baseline_load.js) | k6 `constant-arrival-rate` 模板 |
| 前端实验 | [07-前端工程进阶/demo](07-前端工程进阶/demo) | 渲染流水线、事件循环、CWV、安全演示、VDOM vs Signals |
| 后端幂等/容量 | [08-后端与系统设计/demo](08-后端与系统设计/demo) | 幂等+Outbox+幂等消费者、容量估算 |
| 数据库/中间件样例 | [09-数据库与中间件/demo](09-数据库与中间件/demo) | SQLite 索引、PG 实验 SQL、Docker/Compose/Nginx 样例 |
| Linux/运维工具 | [10-Linux与运维/demo](10-Linux与运维/demo) | 只读诊断脚本、runbook 模板、SLO 燃烧率 |
| 模型训练实验 | [11-模型训练与微调/demo](11-模型训练与微调/demo) | 显存估算、数据体检、训练计划模板 |

---

## 从哪里开始

1. 先读 [00-课程说明](00-课程说明/README.md) 和 [项目蓝图](00-课程说明/01-项目蓝图与演进路线.md)；
2. 起一次 [小云平台](小云平台/README.md)：`python3 platform.py`，跑测试，看网关/编排/计费/会话串起来；
3. 跑一遍 [02-LLM网关/demo](02-LLM网关/demo/README.md) 里的 mock 上游 + 迷你网关，理解流式转发 + 429 分类；
4. 跑 [03-并发与状态/demo/quota_race.py](03-并发与状态/demo/quota_race.py)，亲眼看到并发超扣；
5. 按 01 → 06 模块顺序进入 AI 架构主线；再按岗位/兴趣选 07-11（前端、后端与系统设计、数据库与中间件、Linux 运维、模型训练）；
6. 每章末尾的「深入阅读」和 [深度学习资源地图](00-课程说明/07-深度学习资源地图.md) 用于继续发散。

> 模块结构、课程说明、51 篇章节正文（AI 架构 18 + 前端/后端/数据库中间件/Linux 运维/模型训练 33）、小云平台骨架（V1-V5 教学切片）、19 个自动化测试和可运行 demo 均已落地；生产级适配与实测继续按清单补全。
