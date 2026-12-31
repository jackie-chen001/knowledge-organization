# 01 架构基础 Demo

## 文件

- `baseline_load.js`：k6 恒定到达率（`constant-arrival-rate`）压测脚本。

## 运行前准备

用 02 模块的 demo 起一个 mock 上游和迷你网关：

```bash
cd 进阶版/02-LLM网关/demo
python3 mock_upstream.py --port 9100 --chunk-delay-ms 5 &
python3 mini_gateway.py --port 9200 --upstream http://127.0.0.1:9100 --rpm 100000 --retries 0 &
```

然后：

```bash
cd 进阶版/01-架构基础/demo
k6 run -e TARGET=http://127.0.0.1:9200/v1/chat/completions \
       -e RATE=50 -e DURATION=30s baseline_load.js
```

如果本机没有 k6，且已准备好镜像，可以用 Docker（注意：这可能会拉取镜像，按你的网络环境自行决定）：

```bash
docker run --rm --network host -i grafana/k6 run - \
  -e TARGET=http://127.0.0.1:9200/v1/chat/completions < baseline_load.js
```

## 实验

1. `RATE` 从 10 加到 500，记录 p95/p99、错误率、CPU/内存，找吞吐-延迟拐点。
2. 把 `--rpm` 调低（如 50），观察 429 比例与重试行为。
3. 把 `stream: false` 改成 `stream: true`，思考 k6 的普通 HTTP 指标是否还能反映 TTFT（需要单独测首字节）。
4. 给 mock 上游加 `--latency-ms 500`，观察固定到达率下排队如何放大 p99。
5. 对比「关闭限流」「单进程令牌桶」「Redis 全局限流」的吞吐与超发。

## 看什么

- `http_req_duration` 的 p95/p99；
- `http_req_failed`；
- 吞吐是否随 RATE 线性增长，还是在某点后延迟陡增；
- 网关/上游的 CPU、RSS、连接数。

> 详细压测方法论、容量模型与 coordinated omission 见 06 模块第 1 章。
