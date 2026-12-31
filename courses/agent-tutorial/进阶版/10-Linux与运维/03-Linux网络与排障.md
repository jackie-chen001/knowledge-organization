# 第 3 章 Linux 网络与排障

> 模块：10-Linux与运维  
> 预计时间：2.5 小时

---

## 3.1 线上问题卡片

- 服务端口监听着，`curl` 却超时；
- 高峰期 `ss` 里 `SYN-RECV` 很多、accept 队列溢出；
- `curl` 卡 5 秒才返回，不知道卡在 DNS、TCP、TLS 还是应用；
- 防火墙改完规则，SSH 断了。

**排障要分层：DNS → TCP → TLS → 应用，不要一上来改内核参数。**

---

## 3.2 工具与命令

```bash
ip addr; ip route; ip -s link
ss -s; ss -lntp; ss -tan state established
ss -tan state time-wait | wc -l
ss -tan state close-wait | head
nstat -az | grep -iE 'TcpRetransSegs|ListenOverflows|ListenDrops'
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' https://example.com/
dig example.com +stats
getent hosts example.com
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null
tcpdump -ni any -c 50 'tcp port 443'
```

---

## 3.3 TCP 状态与队列

- LISTEN/SYN_SENT/SYN_RECV/ESTABLISHED/FIN_WAIT_1/2/CLOSE_WAIT/TIME_WAIT/LAST_ACK；
- TIME_WAIT 在主动关闭方，2MSL；TIME_WAIT 多常见于短连接，优先 upstream keepalive；
- CLOSE_WAIT 多通常是应用没 close；
- SYN_RECV 激增：SYN flood / accept 慢 / backlog 小；
- backlog：`listen(backlog)` 受 `net.core.somaxconn` 截断；`tcp_max_syn_backlog` 控制半连接；`tcp_syncookies` 兜底；
- `tcp_tw_recycle` 已移除，不要用；`tcp_tw_reuse` 默认 2（仅 loopback），不要乱改；
- `tcp_fin_timeout` 影响孤儿 FIN_WAIT_2，不影响 TIME_WAIT。

---

## 3.4 DNS 与 TLS

- 应用走 NSS（`/etc/nsswitch.conf` → `/etc/hosts` → DNS），`dig` 绕过 NSS；
- `search` 域/`ndots` 会导致多次查询；
- systemd-resolved 用 `resolvectl status/query`；
- TLS：`openssl s_client -servername` 看证书链、协议、ALPN；
- 连接超时 vs 连接拒绝：前者常见防火墙/安全组丢包/路由；后者端口未监听。

---

## 3.5 防火墙与 conntrack

- `nft list ruleset`、`iptables -S`、`ufw status`、`firewall-cmd --list-all`；
- 只读核查，不要远程 flush；
- conntrack 表满会丢新连接：`cat /proc/sys/net/netfilter/nf_conntrack_count/max`；
- Docker/云安全组/UFW 可能互相覆盖；注意 IPv6。

---

## 3.6 动手实验

1. `python3 -m http.server 18080 --bind 127.0.0.1`，`ss -ltnp` 看 `Send-Q`（Python 默认 backlog 5）与 `somaxconn`；
2. `curl -w` 拆解 DNS/TCP/TLS/TTFB；
3. 对比未监听端口（RST）与被防火墙丢弃（超时）的现象；
4. `dig +trace`、`getent hosts`、`resolvectl` 观察差异；
5. 在隔离 netns 里用 nft 写规则并验证（见第 5 章）。

---

## 3.7 深入阅读

- [ip(8)](https://man7.org/linux/man-pages/man8/ip.8.html)｜[ss(8)](https://man7.org/linux/man-pages/man8/ss.8.html)｜[tcp(7)](https://man7.org/linux/man-pages/man7/tcp.7.html)｜[listen(2)](https://man7.org/linux/man-pages/man2/listen.2.html)
- [ip-sysctl](https://docs.kernel.org/networking/ip-sysctl.html)｜[nf_conntrack-sysctl](https://docs.kernel.org/networking/nf_conntrack-sysctl.html)｜[RFC 9293 TCP](https://www.rfc-editor.org/rfc/rfc9293.html)
- [dig(1)](https://manpages.debian.org/bookworm/bind9-dnsutils/dig.1.en.html)｜[curl manpage](https://curl.se/docs/manpage.html)｜[openssl s_client](https://docs.openssl.org/master/man1/openssl_s_client/)｜[Cloudflare: TIME_WAIT](https://blog.cloudflare.com/when-tcp-sockets-refuse-to-die/)

---

## 3.8 发散思考

1. `ping` 通但服务不可用，可能卡在哪一层？怎么用 `curl -w` 拆？
2. TIME_WAIT 多、CLOSE_WAIT 多分别说明什么？哪些不该改内核？
3. 为什么 `dig` 成功但应用解析失败？
4. `ss -lnt` 的 Recv-Q 和 Send-Q 在 LISTEN 状态分别是什么？
5. 连接超时和连接拒绝的区别？如何快速区分？
6. 远程改防火墙导致失联，事前怎么防？事后怎么救？

---

## 本章小结

- 分层排障：DNS → TCP → TLS → 应用；
- 懂 TCP 状态/队列/backlog/TIME_WAIT；
- 会用 `ss`/`curl -w`/`dig`/`openssl s_client`/`tcpdump`。
