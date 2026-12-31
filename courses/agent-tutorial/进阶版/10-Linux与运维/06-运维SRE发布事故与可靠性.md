# 第 6 章 运维 SRE：发布、事故与可靠性

> 模块：10-Linux与运维  
> 预计时间：3.5 小时  
> 配套模板：[demo/runbook_template.md](demo/runbook_template.md)、[demo/slo_burn_calc.py](demo/slo_burn_calc.py)

---

## 6.1 线上问题卡片

- 一次迁移导致旧实例读不了新字段，发布回滚失败；
- 告警 200 条/天，没人看，真事故时淹没了；
- 错误预算早用完了，但发版照常；
- 备份每天跑，真恢复时发现坏了。

**运维不是「值班救火」，是用变更、SLO、演练和复盘让系统可预期。**

---

## 6.2 发布与变更

- **不可变制品**：同一提交只构建一次，按 digest 晋级环境；禁止生产 `latest`；
- **CI/CD**：自动测试/扫描/构建/部署；OIDC 替代长期云 Key；最小权限；
- **灰度/金丝雀/蓝绿**：按比例放量，自动分析成功率/延迟，失败自动中止；
- **Feature Flag**：部署与发布解耦，kill switch 秒级止血；注意 flag 债务；
- **数据库迁移**：Expand-Contract；迁移独立 Job；设 `lock_timeout`；向后兼容；
- **回滚**：代码/配置/DB/消息都要可回退；回滚要演练；
- **发布冻结**：业务高峰/大促；错误预算联动。

---

## 6.3 配置、密钥与 IaC

- 配置分层 + schema 校验 + fail-fast；配置中心要版本/灰度/回滚/审计；
- 密钥：不进 Git/镜像/日志；短时凭证/轮换/最小权限（Vault/ESO/KMS）；
- IaC（Terraform/OpenTofu）：远程 state + 锁、plan 审核、漂移检测、策略门禁（OPA）；
- GitOps：Git 单一事实源，漂移自愈；注意密钥不能进 Git；
- 配置/基础设施变更要和代码一样评审、可回滚。

---

## 6.4 SLO 与告警

- SLI = good events / valid events；错误预算 = 1 − SLO；
- 99.9%/30 天 ≈ 43 分钟；99.99% ≈ 4 分钟；
- **症状告警**优先于原因告警；多窗口燃烧率：
  - 2% 预算/1h → 14.4x page；
  - 5%/6h → 6x page；
  - 10%/3d → 1x ticket；
  - page 级同时检查长窗口+短窗口；
- 错误预算策略：耗尽后冻结非紧急变更（P0/安全例外）；单次事故消耗 >20% 预算必须 postmortem；
- 告警必须有 owner、severity、runbook。

`demo/slo_burn_calc.py` 可算 burn rate 和剩余预算。

---

## 6.5 值班与事故响应

角色：IC（统筹，不直接修）、OL（排查/止血）、CL（沟通）、Scribe（时间线）、SME。

流程：发现 → 分诊/定级 → 止血（回滚/关 Flag/限流/降级/切流）→ 沟通 → 解决 → 复盘 → 跟踪改进。

Postmortem 模板：summary / impact / timeline / detection / root causes / went well/poorly / action items（owner/期限/验证）。

---

## 6.6 可靠性、备份与容灾

- 备份：全量+增量+WAL/PITR、异地/离线、加密、定期恢复演练（测 RTO/RPO）；
- RTO/RPO 分级；DR 方案（备份恢复/pilot light/warm standby/多活）要演练；
- 降级矩阵、依赖隔离、重试预算+jitter、熔断、fallback 防重试风暴；
- 幂等、对账、数据完整性校验；
- 混沌工程：稳态假设 → 注入 → 观察 → 恢复；最小爆炸半径。

---

## 6.7 K8s 基础与上线检查

- Pod/Deployment/Service/Ingress；requests/limits；startup/readiness/liveness；securityContext；NetworkPolicy；RBAC；
- K8s 不保证 Pod 启动顺序；应用要处理依赖未就绪/重试；
- 何时需要 K8s：多节点 HA、自动扩缩容、多团队共享、声明式发布、平台能力；团队没能力时 Compose + Nginx + systemd 可能更合适。

上线检查（摘自 Demo/清单）：

- 架构/容量/依赖/owner 明确；压测高于峰值；
- SLI/SLO、告警、runbook；
- 不可变制品、灰度/回滚、迁移 expand-contract；
- 备份恢复演练、RTO/RPO；
- 最小权限、密钥、镜像签名/扫描、审计；
- 成本标签/预算/单位成本；
- 发布后 72 小时复查。

---

## 6.8 动手实验

1. 给 `小云平台` 写 2 个 SLO + 多窗口燃烧率告警规则（Prometheus 语法），跑 `slo_burn_calc.py`；
2. 写 3 份 runbook（DB 连接满、上游 429、网关 5xx），让同学限时照做；
3. 做一次 2 小时事故桌面演练：分配 IC/OL/CL/Scribe，产出 postmortem 与 3 个行动项；
4. 设计 Expand-Contract 迁移与回滚步骤；
5. 设计备份/PITR 演练记录模板并填一次假设演练；
6. 写一份「何时上/不上 K8s」ADR。

---

## 6.9 深入阅读

- [Google SRE Book](https://sre.google/sre-book/table-of-contents/)｜[SRE Workbook](https://sre.google/workbook/table-of-contents/)｜[Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)｜[Error Budget Policy](https://sre.google/workbook/error-budget-policy/)｜[Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)｜[Managing Incidents](https://sre.google/sre-book/managing-incidents/)
- [AWS Builders' Library](https://builder.aws.com/learn/topics/builders-library)｜[Ensuring rollback safety](https://builder.aws.com/content/3F04j2yRAAMBuPSPs50xwXZqg01/ensuring-rollback-safety-during-deployments)｜[Handling Overload](https://sre.google/sre-book/handling-overload/)
- [Canary](https://martinfowler.com/bliki/CanaryRelease.html)｜[BlueGreen](https://martinfowler.com/bliki/BlueGreenDeployment.html)｜[Feature Toggles](https://martinfowler.com/articles/feature-toggles.html)｜[ParallelChange](https://martinfowler.com/bliki/ParallelChange.html)
- [DORA Metrics](https://dora.dev/guides/dora-metrics/)｜[FinOps Framework](https://www.finops.org/framework/)｜[Kubernetes Concepts](https://kubernetes.io/docs/concepts/)｜[SLSA](https://slsa.dev/)｜[Chaos Principles](https://principlesofchaos.org/)

---

## 6.10 发散思考

1. 错误预算耗尽但业务要紧急发布，例外流程怎么定？谁负责？
2. 金丝雀只看 CPU 为什么不够？该看哪些用户指标？自动中止条件怎么设？
3. 为什么回滚可能失败？迁移/消息/缓存如何设计成可回滚？
4. 告警 200 条/天，你会怎么治理？哪些删、哪些合并、哪些改成 ticket？
5. 备份从未恢复验证，你怎么向老板证明它有效？
6. 什么时候不该上 Kubernetes？如何写一份有说服力的 ADR？
7. 事故中「先止血还是先找根因」？哪些场景必须保留现场？
8. postmortem 的行动项总是没人做，怎么闭环？

---

## 本章小结

- 变更安全：不可变制品、灰度/回滚、Feature Flag、expand-contract；
- SLO/错误预算/多窗口燃烧率告警、runbook、事故响应、postmortem；
- 备份/PITR/RTO/RPO 要演练；KPIs 要可度量；
- K8s 是选项不是目标。
