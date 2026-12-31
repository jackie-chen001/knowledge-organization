# Toxiproxy 故障注入准备（本地 Compose 可选）

> Toxiproxy 是 TCP 代理，可以用它给「网关 ↔ 上游」「网关 ↔ Redis」之间注入延迟、断连、超时、丢包。
> 需要 Docker 且镜像可用；如果本机没有镜像，按你的网络环境决定是否拉取。

## 1. 启动（示例）

```bash
docker run --rm -p 8474:8474 -p 26379:26379 shopify/toxiproxy:latest
```

## 2. 创建代理：把本地 26379 转发到 mock 上游 9100

```bash
toxiproxy-cli create mock-upstream -l 127.0.0.1:26379 -u 127.0.0.1:9100
```

（也可以用 HTTP API：`POST http://127.0.0.1:8474/proxies`，JSON body 指定 name/listen/upstream。）

然后把网关的上游地址指向 `http://127.0.0.1:26379`：

```bash
python3 进阶版/小云平台/platform.py --gateway-port 9200 --upstream http://127.0.0.1:26379 --rpm 100000
```

## 3. 注入故障

```bash
# 延迟 500ms
toxiproxy-cli toxic add mock-upstream -t latency -a latency=500

# 随机断开连接
toxiproxy-cli toxic add mock-upstream -t reset_peer -a timeout=0

# 限速
toxiproxy-cli toxic add mock-upstream -t bandwidth -a rate=50

# 查看 / 删除
toxiproxy-cli inspect mock-upstream
toxiproxy-cli toxic remove mock-upstream -n latency_downstream
```

## 4. 观察什么

- 网关 p99、TTFT、重试次数、上游放大倍数；
- 429/5xx 分类是否正确；
- 流式请求中途断连时的错误事件与计费结算；
- 熔断/冷却是否触发，恢复时间多长。

## 5. 演练对照

见 [chaos_scenarios.md](chaos_scenarios.md)：场景 2（429 风暴）、3（慢上游/连接池）、4（SSE 断流）。
