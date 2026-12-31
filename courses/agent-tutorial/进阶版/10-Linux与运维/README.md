# 10 Linux 与运维

> 面向后端/全栈开发者，想补 Linux 排障与 SRE/运维体系。  
> 目标：遇到 CPU 高、内存涨、磁盘满、连接超时、发布失败时，有一套可执行的排查顺序和 runbook，而不是靠猜。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [Linux 进程、信号与 cgroup](01-Linux进程信号与cgroup.md) | 进程树/线程、信号、僵尸/孤儿、nohup/setsid、/proc、nice、ulimit、cgroup v2、OOM | 复现 trap/退出码、僵尸进程、MemoryMax 与 OOM |
| 2 | [文件系统、权限与日志](02-文件系统权限与日志.md) | inode、权限/umask、硬软链接、ACL、df/du/inode、deleted-open、logrotate/journald | 复现 df/du 不一致；验证日志轮转与 inode |
| 3 | [Linux 网络与排障](03-Linux网络与排障.md) | ip/ss、TCP 状态、backlog、TIME_WAIT/CLOSE_WAIT、DNS、curl -w、dig、openssl、tcpdump、防火墙 | 用 `ss`/`curl -w`/`dig` 定位 DNS/TCP/TLS/应用层 |
| 4 | [性能排障与 60 秒体检](04-性能排障与60秒体检.md) | USE 方法、top/vmstat/iostat/free/lsof、/proc、strace/perf、load average、iowait、PSS | 受控负载下填一张 USE 表，写排障结论 |
| 5 | [systemd、Shell 与容器基础](05-systemdShell与容器基础.md) | service/timer/journalctl、重启策略、沙箱指令；健壮 Bash；namespace/cgroup/overlayfs/PID1 | 写一个用户级 systemd timer；对比容器 PID1/信号 |
| 6 | [运维 SRE：发布、事故与可靠性](06-运维SRE发布事故与可靠性.md) | CI/CD、不可变制品、灰度/回滚、Feature Flag、配置/密钥、IaC/GitOps、SLO/错误预算/燃烧率告警、on-call、事故响应、postmortem、备份/PITR、K8s 基础与上线检查 | 写 SLO 文档 + 告警规则；做一次事故桌面演练；写 postmortem |

## Demo / 模板

| 文件 | 路径 | 用途 |
| --- | --- | --- |
| 只读诊断脚本 | [demo/readonly_diagnostic.sh](demo/readonly_diagnostic.sh) | 仅收集 CPU/内存/磁盘/网络/进程证据，不改系统 |
| 排障 runbook 模板 | [demo/runbook_template.md](demo/runbook_template.md) | CPU/内存/磁盘/网络/进程/日志模板 |
| SLO 燃烧率计算 | [demo/slo_burn_calc.py](demo/slo_burn_calc.py) | 计算错误预算、burn rate、剩余时间 |

## 深入阅读

- [Brendan Gregg: Linux Performance](https://www.brendangregg.com/linuxperf.html)｜[USE Method](https://www.brendangregg.com/usemethod.html)｜[Linux Load Averages](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html)
- [man7: signal(7)](https://man7.org/linux/man-pages/man7/signal.7.html)｜[pid_namespaces(7)](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)｜[cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [systemd.unit](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)｜[systemd.service](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)｜[systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)｜[journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)
- [ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)｜[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)｜[ip-sysctl](https://docs.kernel.org/networking/ip-sysctl.html)｜[RFC 9293 TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)｜[SRE Workbook](https://sre.google/workbook/table-of-contents/)｜[Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)｜[Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)
- [AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)｜[Canary](https://martinfowler.com/bliki/CanaryRelease.html)｜[BlueGreen](https://martinfowler.com/bliki/BlueGreenDeployment.html)｜[Feature Toggles](https://martinfowler.com/articles/feature-toggles.html)
- [Kubernetes Concepts](https://kubernetes.io/docs/concepts/)｜[Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)｜[HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [The Missing Semester](https://missing.csail.mit.edu/)｜[ShellCheck](https://www.shellcheck.net/)｜[BashFAQ/105](https://mywiki.wooledge.org/BashFAQ/105)

## 发散思考

1. `kill -9` 为什么应该是最后手段？它可能造成哪些不可恢复的后果？
2. load average 很高但 CPU 很空，可能是什么原因？怎么证明？
3. `df` 满了但 `du` 很小，怎么查？为什么删了文件空间还不释放？
4. `TIME_WAIT` 很多、`CLOSE_WAIT` 很多，分别说明什么？哪些不该改内核参数？
5. `ping` 通但服务不可用，可能卡在哪一层？用 `curl -w` 怎么拆？
6. `iostat %util` 100% 就说明磁盘到瓶颈了吗？SSD/RAID 下为什么不一定？
7. 发布回滚为什么可能失败？数据库迁移/消息格式/缓存如何设计成可回滚？
8. 错误预算耗尽但业务要紧急发布，你怎么处理例外？谁负责？
9. 备份从未恢复验证，你如何证明它可用？RTO/RPO 写多少才算数？
10. 什么时候不该上 Kubernetes？Compose + 反向代理 + systemd 能撑到什么规模？

## 完成标准

- 能按 60 秒体检顺序定位 CPU/内存/磁盘/网络/进程问题；
- 能解释并验证容器 PID1、信号、cgroup 资源限制；
- 能写出 SLO、燃烧率告警、runbook 和 postmortem；
- 能设计可回滚的发布与备份恢复演练。
