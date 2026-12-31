# 第 7 章 经典系统设计案例与多租户 SaaS

> 模块：08-后端与系统设计  
> 预计时间：3 小时

---

## 7.1 怎么用这些案例

每个案例都按同一格式：

> 需求/约束 → 容量估算 → 核心组件 → 关键取舍/瓶颈 → 常见错误 → 课堂实验 → 深入阅读

不要背「标准架构」，要能回答：**哪种一致性可以放弃、哪种成本必须支付。**

---

## 7.2 十个案例速览

### 1. URL 短链

- 读多写少，短码唯一、不可枚举、可过期；
- 写 API → 发号/哈希 + Base62 → KV；读 → 缓存 → KV → 302；
- 取舍：301 可缓存但统计失真，302 可统计但多 RTT；哈希要处理碰撞；发号器可能单点；
- 实验：本地 KV + Base62 + 缓存，压测热 key。

### 2. Feed 信息流

- 关注关系下按时间/推荐排序；大 V 百万粉；
- 推模式写扩散（发帖写粉丝收件箱）vs 拉模式读扩散（读时合并）；大 V 混合；
- 常见坑：同步 fanout 千万粉、offset 分页重复/漏、取关权限；
- 实验：内存实现推/拉，造百万粉看写放大。

### 3. 聊天 / IM

- 长连接低延迟；会话内有序；离线补拉、多端同步、已读、在线状态；
- WS 网关 → 会话路由 → 按 conversation 分片序列器（seq）→ 消息库/收件箱；
- presence 用 TTL 近似；群聊写/读扩散取舍；
- 常见坑：客户端时间排序、假设 exactly-once、无 ack/去重、断线不补拉。

### 4. 通知系统

- 多渠道（邮件/短信/推送）、模板、偏好、退订、重试、去重、合规；
- 业务事件 → MQ（按渠道/优先级）→ 模板/偏好/频控/去重 → 渠道适配器 → 回执；
- 失败指数退避 + jitter；超限 DLQ；
- 常见坑：无幂等键、无 DLQ、无限重试、营销与验证码混队列。

### 5. 分布式限流器

- 多实例/多租户公平；限突发与持续速率；低延迟容错；
- 网关/SDK 前置 → 本地桶 + Redis/Lua 原子计数 → 429 + `Retry-After`；
- 取舍：本地快但不准；强一致计数是瓶颈；fail-open vs fail-closed；
- 常见坑：每实例独立计数导致 N 倍超发、边界突刺、NAT 误伤、Redis 热 key。
- 已有实现：`02-LLM网关/02-多租户限流与配额.md`、`03-并发与状态/demo/redis_rate_limit.lua`。

### 6. 文件上传/存储/下载

- 大文件、进度、断点续传、失败重传；下载高可用/鉴权；
- 预签名 URL/分片上传直传对象存储；合并/校验/扫描/转码；下载走 CDN + 短时签名；
- 取舍：应用代理可控但吃带宽；直传扩展好但要预签名与回调校验；
- 常见坑：文件进应用内存、预签名权限过宽/不过期、不校验魔数、分片不幂等、下载不鉴权。

### 7. 订单/支付

- 金额准确、幂等、状态机、回调重复/乱序、对账、退款不可逆；
- 订单状态机 → 支付适配 → 验签/幂等 → 本地事务 + outbox → MQ 履约；定时对账；
- 取舍：2PC 强一致但慢；Saga + 对账更常见；
- 常见坑：只信前端回调、不验签/不去重、金额浮点、重复扣款/发货、无对账。

### 8. 多租户 SaaS

- 共享成本，但数据隔离/合规/配额/计费/噪声邻居/SLA 分层；
- 控制面（租户/套餐/配额/计费）与数据面（按 tenant 路由）；
- 隔离选择：共享表 + RLS / schema / 独立库；按组件选；
- 常见坑：漏 tenant 过滤、只信前端 tenant_id、缓存/队列/对象键漏租户、计量重复/漏记、删租户不彻底。

### 9. 搜索自动补全

- 输入即搜、低延迟、高 QPS；前缀补全、纠错、热词、个性化；
- 客户端防抖/取消旧请求 → 建议服务 → Trie/FST 或前缀索引 + 热度/个性化 → top-k 缓存；
- 取舍：Trie 前缀快但内存大、更新贵；预计算 top-k 快但新鲜度弱；
- 常见坑：不防抖、全量词典塞内存、缓存穿透/热 key、中文分词/拼音缺失。

### 10. API 网关 / BFF

- 统一入口；鉴权、路由、聚合、限流、熔断、灰度、观测；
- 边缘网关 → 按端 BFF（Web/App）→ 领域服务；
- 取舍：胖网关集中但易腐化；BFF 贴合端但重复逻辑；聚合减 RTT 但增部分失败复杂度；
- 常见坑：网关变单体、串行聚合无超时/降级、信任客户端身份头、重试风暴、缺 trace。

---

## 7.3 适合做运行 Demo 的 3 个案例

1. **分布式限流器**（已有 Lua/小云平台）
2. **订单/支付**（SQLite 状态机 + 幂等键 + 回调重复/乱序 + outbox + 对账）
3. **文件上传/存储/下载**（预签名/分片/断点/鉴权；本地对象存储模拟）

适合只讲架构的：Feed、IM、多租户 SaaS、网关/BFF（白板 + 故障推演）。

---

## 7.4 多租户 SaaS 综合实战

做一个 2 页架构评审：

- 租户模型与隔离级别（共享表+RLS / schema / 独立库）；
- 配额/计费/噪声邻居/降级；
- 控制面/数据面拆分；
- 数据删除与合规；
- 成本模型（每租户单位成本）；
- 失败矩阵与 SLO。

---

## 7.5 深入阅读

- [System Design Primer](https://github.com/donnemartin/system-design-primer)｜[High Scalability](https://highscalability.com/)
- [AWS SaaS Lens](https://docs.aws.amazon.com/wellarchitected/latest/saas-lens/saas-lens.html)｜[Azure 多租户架构](https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/overview)｜[PostgreSQL RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [Stripe Idempotent Requests](https://docs.stripe.com/api/idempotent_requests)｜[Stripe Webhooks](https://docs.stripe.com/webhooks)｜[S3 Presigned URL](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)｜[S3 Multipart Upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)
- [AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)｜[Azure Cloud Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/patterns/)｜[DDIA](https://dataintensive.net/)

---

## 7.6 发散思考

1. 短链用哈希还是发号？自定义短码冲突怎么处理？
2. Feed 推/拉模式如何按大 V 粉丝数做阈值切换？阈值怎么定？
3. IM 会话内顺序和可用性冲突时你选哪个？为什么不用全局时间戳排序？
4. 通知系统如何保证验证码比营销短信优先？队列/配额/重试怎么隔离？
5. 支付回调重复且乱序，如何设计状态机与幂等键？
6. 多租户共享表 + RLS 的爆炸半径怎么评估？大客户要不要独立部署？
7. 搜索补全如何平衡「热词新鲜度」与「预计算低延迟」？
8. BFF 和网关的职责边界怎么划？什么逻辑不该放进网关？
9. 选两个案例做 45 分钟白板评审：需求、容量、API、数据模型、一致性、缓存/队列、故障、SLO。

---

## 本章小结

- 10 个案例归为三组矛盾：读写放大（短链/Feed/IM）、可靠交付（通知/上传/支付）、资源与边界治理（限流/SaaS/搜索/网关）；
- 每个设计都能落到「需求→容量→组件→取舍→故障→SLO」；
- 先做 2 个 MVP，其余做架构评审。
