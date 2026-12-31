# Runbook 模板（CPU / 内存 / 磁盘 / 网络 / 进程 / 日志）

> 使用原则：先确认影响面和最近变更；先只读采集证据，再变更；变更前写回滚方案。

## 0. 通用信息

- 告警名称 / SLO：
- 开始时间 / 发现方式 / 影响租户或用户：
- 最近变更（发布/配置/证书/扩缩容/数据迁移）：
- 当前负责人 / 联系方式：

## 1. 先看 60 秒

```bash
date -Is; hostname; uptime
free -m; df -h; df -i; systemctl --failed --no-pager
journalctl -b -p err --since "-15 min" --no-pager | tail -50
vmstat 1 5; ss -s
```

## 2. 按故障类型

### CPU 高 / load 高

```bash
mpstat -P ALL 1 5; pidstat -u -t 1 5; top -b -n1 -o %CPU | head -20
ps -eo stat,pid,comm | awk '$1 ~ /^D/'
```

判断：load 高但 CPU 空 → 查 D 状态/iowait/NFS/磁盘/cgroup 节流/`%st`。
止血：摘流、限流、扩容、降级；留证据后优雅重启，不先 `kill -9`。

### 内存高 / OOM

```bash
free -m; vmstat 1 5
ps -eo pid,comm,rss,%mem --sort=-rss | head -15
journalctl -k -g 'oom|Out of memory' --no-pager | tail -20
systemd-cgtop -m -b -n1 | head
```

判断：看 `MemAvailable`、swap、cgroup `memory.events`，不要只看 `free`。
止血：停泄漏负载/扩容；不要用 `drop_caches` 当修复；保留堆转储/现场。

### 磁盘满 / inode

```bash
df -h; df -i; du -xhd1 / 2>/dev/null | sort -h | tail -20
lsof +L1 2>/dev/null | head -20
dmesg -T | grep -iE 'I/O error|read-only' | tail -20
```

判断：df 满 du 小 → deleted-open/挂载差异；inode 满 → 小文件目录/容器层。
止血：正确轮转/重开日志；清理已知临时目录；扩容；不要对未知路径 `rm -rf`。

### 网络 / 连接

```bash
ip -s link; ss -s; ss -lntp; ss -tanp | head -50
ss -tan state close-wait | head; ss -tan state time-wait | head
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' https://example.com/
dig example.com +stats
```

判断：DNS/TCP/TLS/应用逐层拆；CLOSE_WAIT 多 → 应用未 close；TIME_WAIT 多 → 短连接。
止血：摘流、修连接池、临时放行（从控制台验证）、切 DNS；不要远程 flush 防火墙。

### 进程 / 文件句柄

```bash
ps -eo pid,ppid,pgid,sid,stat,%cpu,%mem,rss,etime,cmd --sort=-%cpu | head -30
cat /proc/PID/status | grep -E 'State|Threads|VmRSS|FDSize'
cat /proc/PID/limits; ls -l /proc/PID/fd | wc -l; lsof -p PID | head
cat /proc/PID/cgroup; cat /proc/PID/oom_score_adj
```

判断：Z 状态找父进程；D 状态看 stack/NFS/磁盘；fd 多查泄漏。
止血：先修泄漏，再在 systemd/容器/K8s 配限额；保留现场。

### 日志 / 审计

```bash
journalctl -u <service> --since "-30 min" -o short-iso --no-pager
journalctl -k --since "-30 min" --no-pager
journalctl --disk-usage
last -n 20; lastb -n 20 2>/dev/null
```

判断：检查时钟同步、日志限速、容器日志是否写 stdout。

## 3. 复盘交接

```
已确认事实（命令输出/日志位置）:
已排除假设:
当前缓解措施与回滚方式:
根因假设与验证结果:
后续行动（负责人/截止时间）:
```
