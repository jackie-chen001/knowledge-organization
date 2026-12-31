# 05 平台与沙箱 Demo

## 文件

- `sandbox_runner.py`：用加固后的 `docker run` 启动一个命令，支持超时 kill 与清理。
- `trace_demo.py`：纯标准库的 trace/span 演示，展示 `trace_id`、父子 span、耗时与属性。

## 说明

- 脚本默认 `--pull=never`，**不会自动下载镜像**；
- 如果本机没有 `python:3.12-slim`，先用 `--dry-run` 看命令，或自行决定是否准备镜像；
- 这是教学用「Docker 基线」，用于演示资源限制与误操作保护；它**不是**敌对多租户安全边界。

## 运行

```bash
cd 进阶版/05-平台与沙箱/demo

# 只看生成的命令，不执行
python3 sandbox_runner.py --dry-run

# 本机已有镜像时：
python3 sandbox_runner.py --image python:3.12-slim \
  --timeout 5 --cmd "python -c 'print(1+1)'"
```

生成的关键参数：

```
--network none
--memory 256m --memory-swap 256m
--cpus 0.5
--pids-limit 64
--user 65534:65534
--cap-drop ALL
--security-opt no-new-privileges
--read-only
--tmpfs /workspace:...,uid=65534
--tmpfs /tmp:...
```

## 动手实验（镜像可用时）

1. **无网络**：`--cmd "python -c 'import socket; socket.create_connection((\"1.1.1.1\", 80), 2)'"`，观察连接失败。
2. **只读根文件系统**：`--cmd "touch /etc/hacked"` 应失败；`--cmd "echo ok > /workspace/a.txt && cat /workspace/a.txt"` 应成功。
3. **CPU 限制**：运行死循环，观察宿主 CPU 占用与容器退出/超时。
4. **pids 限制**：运行大量子进程，观察触顶报错；这是 fork bomb 的最低保障。
5. **OOM**：在容器内分配超过 256m 的内存，观察 OOM kill。
6. **超时回收**：`--timeout 2 --cmd "sleep 30"`，观察脚本 kill 容器并清理。
7. **残留清理**：中途 Ctrl+C 后再 `docker ps -a | grep mini-sandbox`，思考生产环境 reaper 怎么做。

## 安全边界

- Docker 容器共享宿主内核，历史上 runc 多次出现容器逃逸 CVE；
- `--network none` 只阻止外网，不阻止内核提权；
- 对不可信的多租户代码，需要 gVisor / Kata / Firecracker 等更强隔离，并配合控制面（准入、预热、租约、回收、出口代理、凭据隔离）。

## 对应源码

- [e2b-dev/runtime](https://github.com/e2b-dev/runtime)
- [microsandbox](https://github.com/superradcompany/microsandbox)
- [agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox)
- [sandbox-runtime](https://github.com/anthropics/sandbox-runtime)
- [OpenHands software-agent-sdk](https://github.com/OpenHands/software-agent-sdk)
