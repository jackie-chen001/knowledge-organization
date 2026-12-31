# 第 5 章 systemd、Shell 与容器基础

> 模块：10-Linux与运维  
> 预计时间：2.5 小时

---

## 5.1 线上问题卡片

- 服务崩了没人拉起，手动 `nohup` 挂了；
- 定时任务在 cron 里失败，因为 PATH/环境不同；
- 一个 shell 脚本 `set -e` 没生效，错误被吞掉；
- 容器里 PID1 不回收僵尸，`docker stop` 收不到 SIGTERM。

---

## 5.2 systemd

- unit 类型：`.service/.timer/.socket/.target/.path/.slice/.scope`；
- 关键项：`Type=`、`ExecStart=`、`Restart=`（默认 no）、`RestartSec=100ms`、`User/Group`、`WorkingDirectory`、`EnvironmentFile`、`KillMode/KillSignal/TimeoutStopSec`；
- 重启限速默认 5 次/10s；`Restart=always` 可能掩盖崩溃并刷榜；
- `enable` 建启动链接，`start` 才启动；
- `Requires/Wants` 拉依赖，`After/Before` 只排顺序；
- timer：同名 `.timer` + `.service`，`OnCalendar`、`Persistent=true` 补跑、`RandomizedDelaySec` 防惊群；
- journald：`Storage=`、默认 10000 条/30s 限速、`journalctl --disk-usage`/`--vacuum-size`；
- 沙箱：`NoNewPrivileges`、`ProtectSystem`、`ProtectHome`、`PrivateTmp`、`MemoryMax`、`CPUQuota`、`LimitNOFILE`；
- `systemd-analyze security UNIT` 打分。

```bash
systemctl --user list-timers --all
journalctl -u myapp --since "-30 min" -o short-iso
systemctl show -p Restart -p RestartUSec -p KillMode myapp
```

---

## 5.3 健壮 Shell

```bash
set -euo pipefail
d=$(mktemp -d)
trap 'rm -r -- "$d"' EXIT
```

- `set -e` 在 `if`/`&&`/`||` 左侧等场景不生效；`pipefail` 让管道任一失败即失败；不能替代显式检查；
- 退出码：0、1、2、126、127、128+N；`timeout` 124；`grep` 无匹配 1；
- 变量加引号；`find -print0 | xargs -0 -r`；`find -exec ... +`；
- `flock` 防 cron 重入；cron PATH/目录/时区/`%` 转义；
- `ShellCheck` 进 CI。

---

## 5.4 容器基础：namespace / cgroup / overlayfs

- namespace 隔离视图：mount/UTS/IPC/PID/net/user/cgroup/time；
- cgroup 管资源：CPU/内存/pids/IO；
- overlayfs：lower（只读层）+ upper（可写层）+ workdir + merged；首次写 copy-up；删除用 whiteout；
- 容器共享宿主内核；VM 有独立 guest 内核；
- PID namespace 内 PID1：特殊信号语义 + reap 责任；容器内 `/proc` 只看本 namespace；
- 资源超限 OOM 常 exit 137；
- 容器内 `df` 看到宿主磁盘；数据写可写层随容器删除丢失。

```bash
unshare -Ur -m -p -f --mount-proc bash -c 'echo pid=$$; ps -ef'
lsns
```

---

## 5.5 动手实验

1. 写一个用户级 systemd timer，每 5 秒 echo，查看 `list-timers` 与 journal；
2. 故意让服务失败，观察 `Restart=` 与 start-limit；
3. 写 Bash 脚本：strict mode、`trap EXIT`、`mktemp -d`，用 `ShellCheck` 检查；
4. 用 `find -print0 | xargs -0` 处理带空格文件名；
5. 用 `unshare` 观察 PID 1/UID map/网络 namespace；mount overlayfs 验证 copy-up/whiteout。

---

## 5.6 深入阅读

- [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)｜[systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)｜[systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)｜[systemd.exec](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)｜[journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)
- [12-Factor: Processes](https://12factor.net/processes)｜[BashFAQ/105](https://mywiki.wooledge.org/BashFAQ/105)｜[BashPitfalls](https://mywiki.wooledge.org/BashPitfalls)｜[ShellCheck](https://www.shellcheck.net/)｜[Google Shell Style](https://google.github.io/styleguide/shellguide.html)
- [namespaces(7)](https://man7.org/linux/man-pages/man7/namespaces.7.html)｜[cgroups(7)](https://man7.org/linux/man-pages/man7/cgroups.7.html)｜[OverlayFS](https://docs.kernel.org/filesystems/overlayfs.html)｜[pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)

---

## 5.7 发散思考

1. `Restart=always` 有什么风险？什么时候不该自动重启？
2. `enable` 和 `start`、`Requires` 和 `After` 分别是什么？
3. 为什么定时任务要在 cron 里显式设置 PATH/工作目录？
4. `set -euo pipefail` 有哪些坑？还应该做什么？
5. 容器里 PID1 不处理 SIGTERM 会怎样？tini/dumb-init 解决什么？
6. overlayfs 的 copy-up 对性能/磁盘有什么影响？
7. 为什么容器内 root 不等于宿主 root？什么情况下又近似 root？

---

## 本章小结

- systemd 管服务/定时/日志/资源/沙箱；
- Bash 健壮写法：strict mode、trap、find/xargs、ShellCheck；
- 容器 = namespace + cgroup + rootfs；PID1/overlayfs/资源边界要理解。
