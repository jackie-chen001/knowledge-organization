# 第 1 章 Linux 进程、信号与 cgroup

> 模块：10-Linux与运维  
> 预计时间：2.5 小时

---

## 1.1 线上问题卡片

- 一个脚本退出后进程还在，占着端口；
- 容器里 PID 1 是应用，收到 SIGTERM 不退出，10 秒后被 SIGKILL；
- 批量任务 fork 出大量子进程，把宿主机 pids 打满；
- 内存高但没有 OOM 日志，不知道谁被杀。

**先理解进程、信号和资源边界，再谈「重启/加机器」。**

---

## 1.2 进程与线程

- `ps -o pid,ppid,pgid,sid,tty,stat,cmd -p $$`、`pstree -aps $$`；
- 线程共享地址空间/fd，各有 TID；`ps -eLf`、`top -H`、`/proc/PID/task`；
- 生命周期：fork/clone → execve → 退出 → 父 wait；
- 退出码：0 成功、`128+N` 被信号 N 终止（如 SIGTERM 143、SIGKILL 137）；
- `nohup` 只忽略 SIGHUP + 重定向；`setsid` 新建会话；都不是服务监管，生产用 systemd/容器编排。

---

## 1.3 信号

- SIGTERM：请优雅退出；SIGKILL/SIGSTOP 不可捕获/忽略；
- SIGINT：Ctrl+C；
- 应用应捕获 SIGTERM：停止接新流量 → 排空 → 退出；
- 容器 PID1 有特殊信号语义和 reap 责任（见模块 09 Docker/模块 10 第 5 章）。

```bash
bash -c 'trap "echo trapped; exit 42" TERM; sleep 30 & wait $!' &
p=$!; sleep 1; kill -TERM "$p"; wait "$p"; echo "exit=$?"   # 42
```

---

## 1.4 僵尸与孤儿

- 僵尸：已退出但父进程未 wait；`STAT=Z`；`kill` 无效；要修父进程；
- 孤儿：父进程先死，被 PID1/subreaper 收养；
- 容器 PID1 必须 reap，否则僵尸堆积（用 tini/dumb-init 或应用处理）。

```bash
python3 -c 'import os,time; p=os.fork(); (os._exit(0) if p==0 else time.sleep(30))' &
pp=$!; sleep 1; ps -o pid,ppid,stat,cmd --ppid "$pp"; kill "$pp"
```

---

## 1.5 /proc 与资源

- `/proc/PID/status`（State/Threads/VmRSS/FDSize/CapEff）；
- `/proc/PID/limits`、`fd`、`fdinfo`、`cgroup`、`oom_score_adj`；
- `/proc/PID/smaps_rollup` 的 Pss 比 RSS 求和更准（共享页）；
- `nice` 范围 -20..19；普通用户通常只能调高 nice（降优先级）；
- `ulimit`、`prlimit` 是单进程限制；`limits.conf` 只对 PAM 登录会话生效，systemd 服务用 `LimitNOFILE=`。

---

## 1.6 cgroup v2 与 OOM

- cgroup 管组：`memory.max`（硬上限，触发组内 OOM）、`memory.high`（节流）、`pids.max`、`cpu.max`；
- `memory.oom.group=1` 整组一起杀；
- badness/`oom_score_adj` 决定 victim；
- 日志：`dmesg -T | grep -i oom`、`journalctl -k`；
- `systemd-run --user --scope --unit=lab-mem -p MemoryMax=64M sleep 30`。

---

## 1.7 动手实验

1. 演示 trap 退出 42、默认 SIGTERM 143、SIGKILL 137；
2. 制造僵尸，观察 `STAT=Z` 与父进程；制造孤儿看 PPID 变 1；
3. 用 `systemd-run` 限 64M 后分配 128M，看 OOM/Killed；
4. 用 `nice` 调优先级并用 `top` 观察；
5. 查看 `/proc/self/status` 的 `VmRSS`、`CapEff`、`NoNewPrivs`。

---

## 1.8 深入阅读

- [signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)｜[pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)｜[proc_pid_status(5)](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html)
- [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)｜[systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)
- [Brendan Gregg: Linux Load Averages](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html)

---

## 1.9 发散思考

1. 为什么 `kill -9` 是最后手段？应用可能来不及做什么？
2. 僵尸进程为什么杀不掉？怎么定位父进程？
3. 容器里为什么 PID1 要特别处理信号和子进程回收？
4. `memory.max` 和 `memory.high` 的区别？OOM 时为什么看 cgroup 而不是只看 free？
5. `ulimit` 改了为什么 systemd 服务不生效？
6. 怎么区分「应用内存泄漏」和「page cache 占内存」？

---

## 本章小结

- 进程/信号/退出码/僵尸孤儿；
- `/proc`、nice、ulimit/limits.conf 的适用边界；
- cgroup v2 的资源限制与 OOM；容器 PID1 责任。
