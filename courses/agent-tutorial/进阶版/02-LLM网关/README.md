# 02 LLM 网关与中转站

> 对应项目版本：**V1 网关**  
> 统一项目实现：[../小云平台/README.md](../小云平台/README.md)（`services/gateway.py`、`lib/ledger.py`、`lib/rate_limit.py`）  
> 目标：把「转发请求」做成「可治理的多租户 LLM 网关」。

## 学完能做什么

- 写一个支持 SSE 透传、超时、取消、上游错误分类的 OpenAI 兼容网关；
- 用 Redis Lua 实现多租户 RPM/TPM/并发限流，并解释 fail-open / fail-closed；
- 设计 Token 预扣→结算/释放账本，证明并发下不超卖、不重复计费；
- 做路由、fallback、cooldown、熔断、重试预算，复现并治理 429 重试风暴；
- 知道语义缓存在 Agent 流量上的风险与边界。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [流式转发与 SSE](01-流式转发与SSE.md) | OpenAI 兼容协议、SSE/`[DONE]`、上游适配器、超时分层、取消传播、代理缓冲、TTFT | 用 demo 压 100 并发流；对比 `X-Accel-Buffering: no`；记录 TTFT/内存 |
| 2 | [多租户限流与配额](02-多租户限流与配额.md) | RPM/TPM/并发、令牌桶/GCRA/滑动窗口、Redis Lua 原子性、热 key、公平性、`Retry-After` | 非原子限流复现超发 → Lua 修复；注入 Redis 宕机对比降级策略 |
| 3 | [Token 计量与计费一致性](03-Token计量与计费一致性.md) | 流式 usage、预扣/结算/释放、账本、幂等键、outbox、对账、429 分类、缓存 token | 余额 50、100 并发各扣 1，复现超扣；实现 reserve→settle/refund |
| 4 | [路由、回退与稳定性](04-路由回退与稳定性.md) | 多渠道路由、健康检查、权重、fallback、circuit breaker、retry budget、jitter、语义缓存风险、prompt cache 粘性 | 注入 429+`Retry-After`+慢响应复现重试风暴；加入错误分类/预算/cooldown 后对比 |

## Demo（纯 Python 标准库，无需安装依赖）

| Demo | 路径 | 用途 |
| --- | --- | --- |
| Mock LLM 上游 | [demo/mock_upstream.py](demo/mock_upstream.py) | 模拟正常/慢响应/429/500/401、流式 SSE、token usage |
| 迷你网关 | [demo/mini_gateway.py](demo/mini_gateway.py) | SSE 透传、按租户限流、429/5xx 重试与 `Retry-After` 分类 |
| Demo 说明 | [demo/README.md](demo/README.md) | 启动、验证与实验步骤 |

快速开始：

```bash
cd 进阶版/02-LLM网关/demo
python3 mock_upstream.py --port 9100 &
python3 mini_gateway.py --port 9200 --upstream http://127.0.0.1:9100 --rpm 60 --retries 2
```

## 原始项目 / 参考地址

- **LiteLLM**：<https://github.com/BerriAI/litellm>｜[Production](https://docs.litellm.ai/docs/proxy/prod)、[Routing](https://docs.litellm.ai/docs/routing)、[Reliability](https://docs.litellm.ai/docs/proxy/reliability)
- **Portkey Gateway**：<https://github.com/Portkey-AI/gateway>（适合作为迷你网关第一份源码：`src/handlers/retryHandler.ts`、`streamHandler.ts`、`services/cacheService.ts`）
- **New API**：<https://github.com/QuantumNous/new-api>（`.agents/rules/billing.md`，预扣/结算/退款）
- **One API**：<https://github.com/songquanpeng/one-api>
- **Higress**：<https://github.com/higress-group/higress>（ai-proxy / ai-statistics / ai-token-ratelimit / ai-cache）
- **Apache APISIX**：<https://github.com/apache/apisix>（ai-proxy-multi / ai-rate-limiting）
- **Kong**：<https://github.com/Kong/kong>
- **Agent Router（原 Envoy AI Gateway）**：<https://github.com/theagentrouter/agent-router>
- **OpenRouter Provider Routing**：<https://openrouter.ai/docs/features/provider-routing>
- **Anthropic Rate Limits**：<https://platform.claude.com/docs/en/api/rate-limits>（RPM/ITPM/OTPM、cache-aware、ramp limit、spend limit）

### 生产 issue 线索（强烈建议做成故障卡片）

- LiteLLM #46276（事件循环阻塞：gzip 占 165ms，liveness p99 529→34ms）
- LiteLLM #50874（spend 队列 1500→23000 batch，5 分钟 251 次 `55P03` 锁超时）
- LiteLLM #46435（队列满，RSS 571MB→3.36GB；根因未定论，教材标注）
- LiteLLM #46864（418 个空闲连接，实际并发约 40，连接池耗尽无诊断）
- LiteLLM #32785（配额耗尽被当 429 重试 4 次，约 9.6 秒）
- LiteLLM #34399（多 deployment 忽略 `Retry-After: 15`，重试间隔 0.02s）
- LiteLLM #26672（预算缓存过期，$10 key 花到 $217）
- LiteLLM #52034（跨副本预算超支：预算 1.0，最终 Spend 1.6）
- LiteLLM #52335（SDK + tenacity 双重重试）
- New API #5698（`io.ReadAll`、无超时、行锁、OOM）
- New API #6609 / One API #2440（额度 TOCTOU 超卖）
- Portkey #1797（上游中途断开，网关却正常结束 200，无 error event / `[DONE]`）

## 发散思考

1. 如果上游只支持非流式，你会怎样给前端做「伪流式」？代价是什么？
2. 限流应该按请求数、Token、并发还是金额？如果一个租户只发超长 Prompt 但请求数很少，怎么防？
3. Redis 挂了，限流应该放行（fail-open）还是拒绝（fail-closed）？按业务场景分别回答。
4. 429 至少有哪几类？哪些能重试，哪些重试只会烧钱？你如何在做错误分类时不把「配额耗尽」漏掉？
5. 如果网关已经向客户端输出了 50% 的流，上游断了，你会重试吗？怎么设计事件协议让客户端知道「流被截断」？
6. 语义缓存对 Agent 的多轮工具调用流量为什么容易出错？什么情况下绝对不能用？
7. 计费账本为什么要「预扣」而不是「结束后扣」？预扣上限怎么估？调用失败怎么释放？
8. 多租户网关里，一个租户的突发流量如何不拖垮其他租户？配额、队列、并发池、优先级怎么组合？
9. 如果你要把网关从 Python 换成 Go/Envoy，哪些设计可以保留，哪些要重写？什么信号说明该换？

## 完成标准

- 能够复现「超发、重复扣费、429 重试风暴、SSE 截断」四类问题；
- 能解释自己的限流、计费、重试方案在 Redis/DB/上游故障下如何降级；
- 写出至少 2 篇 ADR：限流算法与配额模型、计费一致性方案。
