# 第 7 章 Docker：镜像、构建与运行时安全

> 模块：09-数据库与中间件  
> 预计时间：3.5 小时  
> 配套样例：[demo/Dockerfile.example](demo/Dockerfile.example)、[demo/compose.example.yml](demo/compose.example.yml)

---

## 7.1 线上问题卡片

- 生产镜像 1.2GB，构建 8 分钟，改一行代码重装全部依赖；
- 容器里 `docker stop` 要等 10 秒然后 `137` 被杀，请求中断；
- 把 `.env` 复制进镜像层，`docker history`/`docker save` 能看到密钥；
- 容器 `--privileged` 挂载宿主目录，安全审计直接红牌；
- Compose `depends_on` 没等 DB 就绪，API 启动就崩。

**容器不是小 VM；镜像、构建、运行时、网络、存储、供应链都是边界。**

---

## 7.2 镜像与构建

- 镜像 = 只读层堆叠 + 容器可写层；某层变化导致下游层重建；
- BuildKit 支持 `RUN --mount=type=cache|secret|bind`；
- `.dockerignore` 减少上下文（`.git`、`node_modules`、`.env`）；
- 依赖安装放前面，代码 `COPY` 放后面；`apt-get update && install` 同一个 `RUN`；
- 多阶段构建：编译工具不进生产镜像；
- 基础镜像：slim（Debian 精简）/ alpine（musl，注意兼容）/ distroless（无 shell）/ scratch（静态二进制）。

```dockerfile
FROM python:3.12-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --prefix=/install -r requirements.txt
COPY . .
FROM python:3.12-slim
COPY --from=build /install /usr/local
COPY --from=build /app /app
WORKDIR /app
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

多架构：`docker buildx` + manifest list；QEMU 慢，原生节点/交叉编译更好；注意 `TARGETARCH`。

---

## 7.3 镜像供应链

- tag 可变；发布/回滚以 **digest** 为准；
- BuildKit 生成 provenance/SBOM attestation；Trivy/Scout 扫描 CVE；
- Sigstore/cosign 签名，部署前验证；
- 不要 `latest`；不要只签不验；不要构建时扫一次就结束；
- 密钥不进 `ARG/ENV/COPY/.env`；构建用 `--mount=type=secret`，运行用 secret 文件/外部密钥管理；
- `RUN rm secret` 不会从历史层消失。

```bash
docker buildx imagetools inspect alpine:3.20
trivy image demo/app:1.0
docker buildx build --sbom=true --provenance=mode=max -t repo/app:1.0 --push .
cosign sign --key cosign.key repo/app:1.0
cosign verify --key cosign.pub repo/app:1.0
```

---

## 7.4 进程、信号与健康检查

- **exec 形式** `CMD ["python","server.py"]`：应用是 PID1，能收到 SIGTERM；
- **shell 形式** `CMD python server.py`：`/bin/sh -c` 是 PID1，信号可能不传给应用，10 秒后被 SIGKILL（137）；
- `STOPSIGNAL` 默认 SIGTERM；`docker stop -t` 默认 10s；
- `--init` 用 tini 回收僵尸进程；
- 应用要：收到 SIGTERM → 停止接新流量 → 排空在途 → 退出；
- `HEALTHCHECK`：`interval` 默认 30s、`timeout` 30s、`retries` 3；distroless 无 curl/shell 时用应用内探针或 `python -c`；
- Docker 不会因 unhealthy 自动重启（需 Compose/K8s/Swarm 配合）。

---

## 7.5 运行时最小权限

| 控制 | 作用 |
| --- | --- |
| 非 root `USER 10001` | 降低容器内提权影响 |
| `--cap-drop ALL` + 按需 add | 去掉不必要 Linux capabilities |
| `--security-opt no-new-privileges` | 阻止 setuid/setgid 提权 |
| `--read-only` + tmpfs/volume | 根文件系统只读 |
| 默认 seccomp/AppArmor | 限制危险 syscall/访问 |
| rootless / userns-remap | daemon/容器以非 root 运行（不能防内核漏洞） |
| 不用 `--privileged` / SYS_ADMIN / host 挂载 | 避免等价 root |
| 不挂 `/var/run/docker.sock` | 访问 socket ≈ 宿主 root，只读挂载也不能限制 API |

资源限制：

```bash
docker run --memory=256m --memory-swap=256m --cpus=0.5 --pids-limit=64 ...
```

- `--memory-swap` 与 `--memory` 相同可禁用 swap；只设内存不设 swap 可能用到 swap；
- 137 不一定是 OOM：看 `State.OOMKilled`、事件、dmesg；
- JVM/Node/Go 堆和线程池要按 limits 调整。

---

## 7.6 网络、存储与 Compose

- 默认 bridge；自定义 bridge 支持服务名 DNS + 隔离；`--internal` 无外网；
- `-p 127.0.0.1:8080:8000` 只绑本机；`-p 8080:8000` 默认绑 0.0.0.0 且可能绕过 UFW；
- 容器内 `localhost` 是容器自己；服务发现用服务名；
- volume 持久化；bind mount 开发共享；tmpfs 内存、停即丢；
- `docker compose down -v` 会删命名卷；生产不要随手用；
- Compose：`depends_on` 短语法只控制启动顺序，长语法 `condition: service_healthy` 才等健康；
- `profiles` 控制可选服务；`secrets` 挂载 `/run/secrets/...`；
- 用 `docker compose config` 检查最终配置；生产覆盖文件去掉源码挂载、调试端口、默认密码。

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 10
  api:
    depends_on:
      db:
        condition: service_healthy
    ports: ["127.0.0.1:8080:8000"]
```

---

## 7.7 日志、排障与 K8s 边界

- 应用写 stdout/stderr；`docker logs` 才能看到；
- 默认 `json-file` 不轮转，可能写满磁盘；用 `local` 驱动或 `max-size`/`max-file`；
- `docker inspect` 看 `OOMKilled`/`ExitCode`/`Health`/`RestartCount`；`docker stats`、`docker events`、`docker exec`；
- `distroless` 无 shell，用 ephemeral container/`kubectl debug`；
- 何时上 K8s：多节点高可用、自动扩缩容、多团队共享、声明式发布、平台能力；否则 Compose + Nginx + systemd 可能更合适；
- K8s 最小概念：Pod/Deployment/Service/Ingress、requests/limits、startup/readiness/liveness probe、securityContext、NetworkPolicy、RBAC。

---

## 7.8 动手实验

1. 建一个多阶段 Dockerfile，对比优化前后镜像大小/构建时间；
2. 对比 exec 与 shell 形式 `CMD` 的 `docker stop` 日志/退出码；
3. `--memory=64m` 运行分配 128MB 的程序，检查 `OOMKilled`；
4. `--cap-drop ALL --read-only --tmpfs /tmp` 验证写根目录失败；
5. 把密钥 `COPY` 进镜像再 `RUN rm`，`docker save` 后 grep 仍能找到；改用 BuildKit secret mount；
6. 用 Compose 启动 DB + API，验证 API 等 DB healthy 后才启动；
7. 只读挂载 docker.sock 的容器访问 `/version`，证明仍可调用 API。

---

## 7.9 深入阅读

- [Docker Best Practices](https://docs.docker.com/build/building/best-practices/)｜[Multi-stage](https://docs.docker.com/build/building/multi-stage/)｜[Build cache](https://docs.docker.com/build/cache/)｜[Build secrets](https://docs.docker.com/build/building/secrets/)｜[Build attestations](https://docs.docker.com/build/attestations/)
- [Engine security](https://docs.docker.com/engine/security/)｜[Seccomp](https://docs.docker.com/engine/security/seccomp/)｜[Rootless](https://docs.docker.com/engine/security/rootless/)｜[Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)｜[Compose production](https://docs.docker.com/compose/how-tos/production/)
- [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)｜[NIST SP 800-190](https://csrc.nist.gov/pubs/sp/800/190/final)｜[SLSA](https://slsa.dev/)｜[Sigstore](https://docs.sigstore.dev/)｜[Trivy](https://trivy.dev/)
- [Kubernetes Concepts](https://kubernetes.io/docs/concepts/)｜[Pods](https://kubernetes.io/docs/concepts/workloads/pods/)｜[Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

---

## 7.10 发散思考

1. 为什么 `COPY . .` 放在依赖安装前面会让缓存失效？
2. 多阶段构建为什么能减小镜像？它能不能解决密钥泄漏？
3. 为什么 shell 形式 `CMD` 会导致 SIGTERM 收不到？怎么验证？
4. `--read-only`、非 root、cap-drop、seccomp 各自防什么、不防什么？
5. 为什么「只读挂载 docker.sock」仍然危险？
6. 什么时候不需要 K8s？Compose 的边界在哪里？
7. 镜像 digest 固定后如何持续打补丁？如何做灰度/回滚？
8. 容器日志为什么会写满磁盘？你会在 Compose/K8s 里怎么配？

---

## 本章小结

- 镜像分层/缓存/多阶段/供应链（digest/SBOM/签名/扫描）；
- PID1、exec form、STOPSIGNAL、优雅停机、healthcheck；
- 最小权限、资源限制、网络/存储隔离、Compose 依赖与 secrets；
- 容器共享宿主内核；不可信多租户需 microVM/gVisor（见 05 模块）。
