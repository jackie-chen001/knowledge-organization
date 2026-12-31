#!/usr/bin/env bash
# Read-only Linux diagnostic snapshot. Does not change system state.
# Usage: bash readonly_diagnostic.sh | tee diagnostic-$(date +%F-%H%M).txt
set -u

section() { printf '\n===== %s =====\n' "$1"; }

section "identity / time"
date -Is; hostname; uname -a; head -3 /etc/os-release 2>/dev/null || true

section "uptime / load"
uptime

section "memory"
free -m 2>/dev/null || true
grep -E 'MemTotal|MemAvailable|SwapTotal|SwapFree' /proc/meminfo 2>/dev/null || true

section "disk / inode"
df -h 2>/dev/null | head -20; df -i 2>/dev/null | head -20

section "top CPU processes"
ps -eo pid,ppid,stat,%cpu,%mem,rss,etime,comm --sort=-%cpu 2>/dev/null | head -15 || true

section "failed systemd units"
systemctl --failed --no-pager 2>/dev/null || true

section "recent errors (journal)"
journalctl -b -p err --since "-15 min" --no-pager 2>/dev/null | tail -40 || true

section "kernel OOM / IO errors"
dmesg -T 2>/dev/null | grep -iE 'out of memory|oom|i/o error|read-only' | tail -20 || true

section "vmstat (3 samples)"
vmstat 1 3 2>/dev/null || true

section "sockets summary"
ss -s 2>/dev/null || true
ss -lntp 2>/dev/null | head -30 || true

section "TCP states"
ss -tan 2>/dev/null | awk 'NR>1 {print $1}' | sort | uniq -c | sort -nr | head -10 || true

section "disk IO (3 samples, 1s)"
iostat -xz 1 3 2>/dev/null | tail -40 || true

section "done"
echo "Read-only snapshot complete. Save the output before making any change."
