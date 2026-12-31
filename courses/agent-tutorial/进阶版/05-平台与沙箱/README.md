# 05 Agent 平台与沙箱

> 对应项目版本：**V4 平台与沙箱**  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`lib/sandbox.py`、`/api/sandbox/runs`、`lib/trace.py`、`/metrics`）  
> 目标：把 Agent 放进可控、可观测、多租户的运行时里。

## 学完能做什么

- 用 Docker 基线实现配额、无网、只读、非 root、超时回收、流式输出；
- 解释普通 Docker 为什么不是敌对多租户边界，对比 gVisor / Kata / Firecracker / WASM；
- 设计沙箱控制面：准入、WarmPool、快照、租约、reaper、出口代理、凭据代理；
- 设计多租户平台：租户模型、RBAC/资源 ACL、配额预扣、服务拓扑、队列隔离；
- 用 OpenTelemetry 串起网关→编排→沙箱→上游的全链路 trace，并定义 SLO 与评测门禁。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [沙箱执行平台](01-沙箱执行平台.md) | Docker 基线（cgroup、无网、只读、非 root、cap-drop、pids-limit）；隔离原语对比；控制面：准入、预热、快照、租约、reaper、出口代理、凭据代理 | 迷你沙箱服务：submit/exec/stream/cancel/reap；fork bomb、OOM、超时、孤儿回收；对比「Docker 不是敌对多租户边界」 |
| 2 | [多租户平台工程](02-多租户平台工程.md) | 控制面/数据面、租户模型、RBAC/ReBAC、资源 ACL、API Key、配额、计费、服务拓扑、队列隔离 | 加租户隔离与配额；IDOR/XFF 测试；noisy neighbor 压测；画信任边界 |
| 3 | [可观测性与 SLO](03-可观测性与SLO.md) | OTel GenAI、trace 贯穿各层、Prometheus/Grafana、Langfuse、SLI/SLO/错误预算、评测集与回归门禁 | 一条请求全链路 trace；3 个 SLI 与 SLO；一次 eval 回归；错误预算耗尽演练 |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 沙箱执行器 | [demo/sandbox_runner.py](demo/sandbox_runner.py) | 生成并执行加固后的 `docker run` 命令；超时 kill/回收；`--dry-run` 只打印命令 |
| Trace 演示 | [demo/trace_demo.py](demo/trace_demo.py) | 纯标准库模拟 trace_id / 父子 span / 耗时 / 属性 |
| Demo 说明 | [demo/README.md](demo/README.md) | 运行方式、参数、实验任务 |

快速开始（需要本机 Docker，且镜像已存在；脚本默认 `--pull=never`，不会主动下载）：

```bash
cd 进阶版/05-平台与沙箱/demo
python3 sandbox_runner.py --dry-run
# 如果本机已有 python:3.12-slim：
python3 sandbox_runner.py --image python:3.12-slim --timeout 5 --cmd "python -c 'print(1+1)'"
```

## 原始项目 / 参考地址

### 沙箱与隔离

- **E2B runtime**：<https://github.com/e2b-dev/runtime>｜先读 `docs/ARCHITECTURE.md`
- **microsandbox**：<https://github.com/superradcompany/microsandbox>
- **agent-sandbox**：<https://github.com/kubernetes-sigs/agent-sandbox>｜`docs/security/threat_model.md`、`docs/performance-tuning.md`
- **sandbox-runtime**：<https://github.com/anthropics/sandbox-runtime>
- **gVisor**：<https://github.com/google/gvisor>｜<https://gvisor.dev/docs/>
- **Firecracker**：<https://github.com/firecracker-microvm/firecracker>｜<https://firecracker-microvm.github.io/>
- **Kata Containers**：<https://github.com/kata-containers/kata-containers>
- **OpenHands software-agent-sdk**：<https://github.com/OpenHands/software-agent-sdk>
- **Docker 资源限制/安全**：<https://docs.docker.com/engine/security/>

### 平台架构与源码

- **Dify**：<https://github.com/langgenius/dify>（`docker/docker-compose.yaml`、`api/extensions/ext_celery.py`、`api/services/billing_service.py`、`api/core/app/apps/streaming_utils.py`）｜[Security Advisories](https://github.com/langgenius/dify/security/advisories)
- **FastGPT**：<https://github.com/labring/FastGPT>（`.agents/design/core/workflow/bullmq-workflow-scheduling.md`、`quotaLock.ts`、`streamResume.ts`）
- **RAGFlow**：<https://github.com/infiniflow/ragflow>（`internal/engine/nats/nats.go`、`internal/ingestion/service/ingestion_service.go`、`sandbox-executor-manager`）
- **MaxKB**：<https://github.com/1Panel-dev/MaxKB>（`message_queue.py`、`chat_user_token_quota.py`）
- **Bisheng**：<https://github.com/dataelement/bisheng>（`architecture-critique-cross-tenant-role-policy-20261112.md`）
- **n8n**：<https://github.com/n8n-io/n8n>（Queue Mode / Concurrency Control）
- **Coze Studio**：<https://github.com/coze-dev/coze-studio>

### 可观测性与评测

- [OpenTelemetry GenAI SemConv](https://github.com/open-telemetry/semantic-conventions-genai)
- [Langfuse](https://github.com/langfuse/langfuse)、[Arize Phoenix](https://github.com/Arize-ai/phoenix)
- [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)
- [Anthropic: Claude Code Sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)

## 发散思考

1. 容器共享宿主内核，为什么它适合「防误操作/资源滥用」但不适合「运行敌对多租户代码」？你会把边界画在哪？
2. 如果沙箱默认无网络，Agent 要装依赖怎么办？预热镜像、包代理、按阶段开放网络，各自代价是什么？
3. 沙箱暂停/恢复要保存内存、文件系统还是只保存文件？如果保存内存，跨节点怎么迁移？
4. WarmPool 能降低冷启动，但空闲沙箱也在花钱；如何用 SLO 和成本算出「预热多少」？
5. 租户 A 的代码 fork bomb/OOM 影响到租户 B，问题可能出在哪些层？cgroup、调度、节点隔离还是队列？
6. 为什么「只信任一层代理」很重要？`X-Forwarded-For`/`CF-Connecting-IP` 被伪造时，限流和审计会怎样失效？
7. 凭据放在沙箱里和放在出口代理里，安全边界差在哪？如果必须放进沙箱，怎么降低影响？
8. 如果 trace 里记录了完整 Prompt 和用户数据，如何做脱敏同时还能排障？多个 exporter 并行时怎么保证不泄漏？
9. 一个多租户平台的配额预检和真实扣费分离，会发生什么？预扣失败/进程崩溃后怎么回收？

## 完成标准

- 能写出沙箱威胁模型：保护什么、防谁、不防什么；
- 能跑通一个受控执行、超时 kill、孤儿回收的实验；
- 能给出一条跨网关/编排/沙箱的 trace，并定义 3 个 SLI；
- 能列出平台上线前必须检查的 5 个安全默认值。
