# X 收藏全集：分类重点 · 实学笔记 · 精华原文

> 一份文件整合全部成果，结构如下：
> **第一部分 分类重点**：120 条按 11 类整理，每条重要度、重点、与我们的关系——先看这个决定学什么。
> **第二部分 仓库实学笔记**：13 个核心仓库真读真跑的机制、坑、教学讲法。
> **第三部分 运行证据**：命令、退出码、输出，证明跑过什么、没跑什么。
> **第四部分 120 条精华原文**：每条出处链接与知识点，查证用。
> 旧版讲稿与演示已归档，不再维护。

---

# 第一部分：分类重点

# 120 条收藏按分类整理（学过一遍后的详细判断）

> 用法：按分类看，不要混读。每条标重要度：★★★ 重点学 / ★★ 懂思想 / ★ 知道即可 / ✕ 跳过。每条讲清三件事：它是什么、重点在哪、和我们有什么关系。

---

## 分类一：编排与多 Agent（怎么组织 Agent 干活）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 26 | Orca 6 步搭多 Agent 团队、L0–L3 分级 | ★★★ | 全收藏最实用的编排框架。先分级再决定多 Agent，先 L2 试点。直接写进平台设计，决定成本风险 |
| 37 | 动态 Workflow 六模式 | ★★★ | 为任务现写 harness：扇出汇总、对抗验证、锦标赛等。平台编排模式清单，代价 token 大涨需预算 |
| 5 | session-master-kit 台账协调 | ★★★ | brief-check、植入故障、review 压缩不 pass。状态外置是多 Agent 地基，团队协作管理抓手 |
| 1 | noodle 通宵软件工厂 | ★★ | schedule 字段、mise 快照设计可抄；全自动合并别学，PR 数自报 |
| 92 | 主 Agent 只指挥实测 | ★★ | 一天烧 1.5B token 的反面教材。审核轮次设上限，换好模型仍最有效 |
| 66 | 子 Agent 并行经验 | ★★ | 并行拆分与回收经验，平台派单参考 |
| 89 | 对话/执行 Agent 分离 | ★★ | 陪聊派单与后台执行分离，平台入口设计参考 |
| 23 | 多 Agent 四件套 Orca/Magpie/Ego/Cua | ★ | 组合逻辑懂即可，多账号额度池有条款风险 |
| 58 | 三模型协同工作流 | ★ | 模型分工思路，细节营销化 |
| 65/80 | Goal-Driven 多 Agent | ★★ | 只做可验证目标，目标驱动思想可借，自推成分打折 |
| 87 | Orbi 黑灯工厂 | ✕ | 全自动合并发版叙事，风险远大于收益 |
| 81 | Aexus 多 Agent IDE | ✕ | 早期自推，成熟度存疑 |
| 46 | piwork 团队工作区 | ★ | 团队工作区形态参考，早期项目 |
| 88 | Multica 接飞书 | ★ | 企业入口在飞书的观察，无方法 |

## 分类二：上下文与记忆（长任务不越聊越蠢）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 4 | Compaction 长文 | ★★★ | 允许遗忘必须能找回，可恢复性决定上限。平台长任务、我们数据平台审计，精读 |
| 19 | RSI 闭环 | ★★ | 执行→记录→提炼规则→评测验证。实质反思+记忆+评测，防错误经验自我强化 |
| 41 | Hindsight 共享记忆 | ★★ | retain/recall/reflect 接口设计可借，数字厂商口径存疑，防记忆污染 |
| 16 | AGENTS.md 配置 | ★★ | 规范文件只留代码看不到的约束，链接会失效存内容不存链接 |
| 27 | 120 个架构术语 | ★★ | 说不清架构 AI 写不出，当速查表，团队术语统一 |
| 51 | RSI 演示幻灯片 | ✕ | 概念演示无实证 |

## 分类三：评测与验证（证明真的变好）★我们最缺

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 24 | 官方最佳实践 setup 转向 | ★★★ | 全收藏第一。check.sh、验收先行、deny、CI 同套。团队规范直接照此立 |
| 44 | Uber skills 轨迹评测 | ★★★ | 分层+轨迹+消融，70–90% 通过率有信息量。平台 skill 治理蓝本 |
| 31 | eval-builder | ★★★ | 历史 PR 转回归评测。Code Review 抓问题率就该这么测 |
| 40 | DeepEval | ★★ | 指标目录+avoid_when，确定性指标零成本。工具选它或 promptfoo 一个 |
| 34 | gstack | ★★ | 价值在诚实对照实验公布败绩；默认护栏有缺口实测。别学全套 skill |
| 63 | 监督比你聪明的人 | ★★★ | 只给约束验收、纠正沉淀 lint 倒金字塔。团队带 Agent 的哲学 |
| 77 | 土豆姐代码垃圾演讲 | ★★ | 代码库坏模式被照搬，园艺除草。团队代码质量意识 |
| 6 | 单元测试已死 | ★★ | 投入移 E2E/契约/安全发布，高风险逻辑仍单测 |
| 43/94 | 分层 Code Review | ★★ | 自审→AI→人工→CI，噪声治理人只看高风险。Code Review 迭代参考 |
| 29 | Addy 工作流 | ★★ | 自验证 loop、子 Agent 互审、复现测试先行 |
| 35 | 验证分层 Lean/TLA+/E2E | ★ | 形式化只适合核心模块，懂分层即可 |
| 79 | 提示词实验成本数据 | ★★ | 收益连 token 成本算，所有权提示 +70% token。中转站成本账 |
| 48 | 批判性思维防认知投降 | ★★ | 先写判断再看输出，审查制度化。团队培训材料 |

## 分类四：安全与护栏（边界就是产品）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 97 | sandbox-runtime | ★★★ | 凭据哨兵、不降级、公开已知绕过。中转站直接照搬凭据设计 |
| 52 | 成本护栏 | ★★★ | 预算/白名单/熔断/成本日志进 harness。平台和中转站必备 |
| 62 | DBX 权限分级 | ★★ | 数据库 MCP 分级、生产默认只读。我们数据平台/平台数据接入 |
| 9 | garak 红队扫描 | ★★ | probe/detector 成对、危险默认关、假目标离线测。需求出现再装 |
| 30 | 安全工具链五件套 | ★★ | Trivy/Gitleaks/ZAP/Promptfoo/mitmproxy 组合，授权测试边界 |
| 15 | CVEDeck 漏洞情报 | ★ | CVSS+KEV+EPSS 排序思想，工具需审计 |
| 50 | gflow --no-spend | ★★ | 花钱动作先确认，护栏设计小样本 |
| 39 | tailcat 直连 | ★ | 连接串即凭证，生产慎用 |
| 28 | Skydive 逆向 | ★★ | 截图+AX 双通道、共享控制 NACK。桌面 Agent 设计参考，绑定 macOS |

## 分类五：RAG 与数据（选型与成本账）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 2 | 8 种 RAG 架构 | ★★★ | 按失败模式升级，先 Hybrid+重排。知识库选型顺序 |
| 11/96 | Postgres 全家桶 | ★★★ | 一库多用减运维，加中间件前先看 PG。平台/我们数据平台数据底座 |
| 13 | PG+DuckDB+MotherDuck 架构 | ★★★ | 状态与算力分离。我们数据平台的数据层蓝本 |
| 3 | RAGFlow | ★★ | 解析管线思想可借，Go 重写、7 服务太重、默认密码坑。慎引入 |
| 7/12 | DuckDB 专题与免费书 | ★★ | 嵌入式分析值得上手，duckdb_fdw 桥接 PG |
| 10/14 | DuckLocal | ★★ | 人 GUI+Agent JSON 双界面、受限模式。呈现设计参考 |
| 106 | RelayKit 格式转换 | ★★ | 中转站格式转换现成件，评估后可用 |

## 分类六：Skills 治理与常驻 Agent（规模化问题）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 84 | mcode-stack/taste-to-checks | ★★★ | 纠正两次变检查、落点强度表。团队复利方法，只学这一个 skill |
| 76/71 | 常驻 Agent 五部件 | ★★★ | 收件箱/计时器/记忆/权限/发件箱。平台常驻设计预留 |
| 74 | 挂起/恢复 | ★★ | 90% 空闲等待，短命+长等待重构。常驻成本 |
| 56/73 | Plugins 打包分发 | ★★ | skills+commands+connectors 打包，平台分发形态 |
| 55 | MCP sampling/interactive apps | ★★ | 工具反向请求模型、交互应用。平台 MCP 设计预留 |
| 68 | Code Mode | ★★ | 避免百个工具定义占 50–70k token。平台工具暴露方式 |
| 82 | DeepSeek Harness 教程 | ★ | 模式分档清单，增长数字无出处 |
| 113/114 | ELI5/热核审查 Skill | ★ | 单点 skill 需要时查 |

## 分类七：UI 与生成式界面

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 18 | Intelligent UI 受控渲染 | ★★★ | 模型出组件描述前端白名单渲染。我们数据平台的呈现边界 |
| 42 | open-intelligent-ui | ★★ | 实测 9.5k token/轮、gallery 生产 404。成本账样本 |
| 101/102 | open-claude-ui 逆向 | ★ | 交互动效参考，与主线无关 |
| 103 | Maka Rust 重写 | ✕ | 自推无数据 |

## 分类八：教材与课程（查学分开）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 91 | 阿里云 Agent Handbook | ★★ | 工程手册查 5/6/10 章，难题库好用 |
| 59 | 《深入理解 AI Agent》 | ★★ | 原理教材学 2/7/10 章，111 实验 |
| 78 | CS329Z | ★ | 看大纲知前沿结构 |
| 85 | Anthropic 内部实录 | ★★ | 给足上下文拆小任务人工验收，团队案例 |
| 95 | 6 个月工程师路线 | ★ | 阶段路线参考，观点型 |
| 8/112 | 系统设计笔记 | ★ | 面试速览，限流队列缓存可迁移 |
| 64 | 软件工程手册书评 | ★ | 书目参考 |
| 118/120 | FastAPI 教程/CS50 | ★ | 基础补课需要时看 |

## 分类九：认知、组织、变现、财务（只想不学）

| 编号 | 内容 | 重要度 | 重点与关系 |
|---|---|---|---|
| 20/22 | Elad Gil 2027 加速 | ★★ | AI 进组织层重组流程，利益关联打折。方向判断 |
| 36/38 | 野心是瓶颈 | ★★ | 实验漏斗、kill date、revert rate。任务拆解框架，倍数营销 |
| 17 | 先卖后建变现 | ★★ | 找有预算痛点人工验证再自动化。创业顺序，收益叙事打折 |
| 53/107 | AI Native 公司/工作流竞争力 | ★ | 组织观点浏览 |
| 32 | Noah 财务长文 | ★★ | 自由月数、避零、Wealth Day。个人财务，非工作 |
| 99 | 垂直个人代理 | ★ | 刚需拒答空间观点 |
| 61 | 一人做游戏过审 | ★ | 个案经验 |

## 分类十：工具清单与单点技巧（知道即可）

21 GitCharm、25 付费课、33 Spotlight 发热、60 个人技术栈、67/108/115/117 工具流教程、69 阿里 Code Review（★可评估）、70 chat-demo、72 Kiri、75 Claude 功能清单、83 旧闻、86 模型发布、105 防封号、109 WiFi 工具、110 免费 VPS、111 Edgechat、116 免费替代清单、119 远程工作清单——需要时查，不进学习计划。69 阿里 Open Code Review 与我们 Code Review 迭代相关，值得单独评估。

## 分类十一：重复与无关（跳过）

重复转发 22/38/45/47/49/57/80/102；成人生活 54/90/93/98/100/104。共 14 条，直接跳过。

---

## 汇总判断
- ★★★ 共 16 条，是学习计划本体：26/37/5、4、24/44/31/63、97/52、2/11/13、84/76、18
- ★★ 约 35 条懂思想；★ 约 45 条知道即可；✕ 与跳过约 24 条
- 学习顺序：分类三评测 → 分类一编排 → 分类四护栏 → 分类二上下文 → 分类五数据 → 分类六治理 → 分类七 UI；分类九想一遍，八查阅，十十一跳过


---

# 第二部分：仓库实学笔记与运行证据

# A 组学习笔记：编排与 Skills 类仓库深学

> 学习方式说明（诚实标注）：noodle / session-master-kit / gstack 已 clone --depth 1 到 `~/workspace/x-learning/A/` 并逐文件读原文；mcode-stack 克隆时中断，改读 GitHub 页面与单个 SKILL.md 原文。
> **运行状态：四个仓库均未实际运行。** 克隆结果未通过执行风险检查，按安全规则不得运行/安装/测试仓库代码。因此下文「实际跑了什么」一律写未跑及原因，不编造输出；练习设计为学员在自己可信环境执行。

---

## 1. poteto/noodle（#1 通宵软件工厂）

### ① 怎么工作（机制+证据）
- 本质不是多 agent 聊天，而是**让 skill 自己跑的循环**：skill 的 frontmatter 加 `schedule:` 字段（自然语言触发条件，如 "After an agent session completes"），调度 agent 读这些字段判断何时派单（`docs/concepts/skills.md`、`docs/introduction.md`）。
- 循环六步（`docs/concepts/scheduling.md`）：Brief 把 backlog/活跃 agent/历史/容量/可调度 skill 汇成 `.noodle/mise.json` 快照 → 调度 agent 写工单 `.noodle/orders-next.json` → 校验后提升为 orders.json → 按 stage 派 agent → 隔离 git worktree 执行 → 串行合并回主分支。文件变化即触发新一轮。
- 工单 stage 可指定不同 provider/model/runtime，`group` 字段表达依赖图（同组并行、组间串行）；`max_concurrency` 控制并行数，合并队列串行防冲突。
- 记忆层是可选外挂 brainmaxxing：`brain/` markdown 库 + reflect/meditate/ruminate 三 skill 形成自学习闭环，核心循环不依赖它（`docs/concepts/brain.md`）。
- 实现是 Go 程序（根目录 dispatcher/ loop/ brain/ worktree/ monitor/ 等包，`main.go`、`root.go`），skill 发现扫描 `.agents/skills/`，同名先到先得、可覆盖内置。

### ② 实际跑了什么
未跑。原因见顶部说明。仅读了 README、docs 概念页与目录结构。

**【2026-12-31 晚补跑】** 原二进制未跑通：无 Go 工具链，`go build` 退出码 127；未下载外部二进制。机制等价验证：复刻 `internal/orderx` 工单校验核心规则跑 4 样例全对（未知字段拒绝、重复 ID 判重含空格绕过、completed 终态拒绝）。详见 `A-运行证据.md`。

**【2026-12-31 本体真跑】** go.dev 官方 Go 1.26.12 工具链隔离安装（sha256 校验 OK）。原仓库构建因缺 `ui/dist/client` 退出码 1；副本加占位后构建成功（15MB，v0.1.5）。核心包测试 orderx/dispatch/reducer/state 全过。隔离仓库 skills list/status/schema/worktree create 均退出码 0。实测发现：不支持的 provider 警告后回退 claude 不退出，配置写错可能真派单。`start` 真派单未跑。详见 `noodle-运行证据.md`。

### ③ 坑与存疑
- 「通宵合 3127 个 PR」是原帖自报，仓库内无可复现证据；PR 数≠质量。
- 调度判断全靠 LLM 读散文条件，无确定性保证；自动合并回主分支风险高，必须外加测试门禁与人工审查，文档未强调。
- README 极简，安装靠让 agent 读 INSTALL.md——把安装交给 agent 本身就是供应链风险面。

### ④ 教学讲法+实操
讲法：用「skill 加 schedule 字段 = 定时任务的自然语言版」切入，再讲 mise 快照→工单→worktree→串行合并这条流水线，强调状态全在文件里可检查。
实操（学员可信环境）：给一个 review skill 写 `schedule:` 字段，手工模拟一轮：写 mise.json 快照、让 agent 写 orders-next.json，人工校验工单是否合理，再决定是否真派单。

### ⑤ 值得抄的设计
- `schedule:` 散文触发字段：把「何时跑」和 skill 本体绑在一起。
- mise 快照文件：调度器看到什么，人就能检查什么。
- 工单 stage 的 group 依赖图 + 每 stage 独立路由模型。

---

## 2. lsliwko/session-master-kit（#5）

### ① 怎么工作
- 一个 master session 持锁协调，任务/问题编号 T<n>/Q<n> 台账存项目文件，master 给子 agent 写 brief、审结果、关任务；换 provider/重启后从同一批文件接续（`README.md`）。
- brief 是骨架文件（`briefs/t1-*.md`），kit 只生成不启动 worker；填完占位符后 `brief-check` 校验，人再启动 worker——**不自动派单**，和 noodle 形成对照。
- 架构分层严格（`ARCHITECTURE.md`）：smk 包 0–10 层，模块只能向下 import，有 import test 查 AST 强制；ledger 事件只追加、锁内分配 ID、原子替换文件。
- 配套：SQLite 本地代码/文档搜索索引、token/成本按任务记账、handover 文件、并行工作副本顺序合并、联合审查时给每个改动植入故障验证其测试能否抓到（fault planting）。
- 一个很工程化的细节：reviewer 的状态只在上下文里、压缩即丢细节，所以 review 有上限、压缩后不许 pass、faults 写入文件 outlive 上下文，并给了对照小实验（10 个植入故障，压缩组找到 4/4，大窗口组 7/7）。

### ② 实际跑了什么
未跑（同上）。读了 README、ARCHITECTURE、examples 目录结构。README 称零依赖 Python 3.12+、有只读 tour 示例，但未验证。

**【2026-12-31 晚补跑】** 真跑通：tour 退出码 0（0.577s）；brief-check 对模板占位符退出码 1、填好退出码 0（只认模板 token，防误报）；自带 smoke 测试 26 PASS / 0 FAIL / 1 SKIP（14s）。详见 `A-运行证据.md`。

### ③ 坑与存疑
- 体量远超「kit」印象：ARCHITECTURE 模块清单数百个文件，dashboard/hooks/providers 全套，引入成本不低。
- 升级会覆盖 `plugins/task_progress.py` 本地修改且成功后不留备份，README 明示——真实坑。
- token 节省百分比为单项目自测；arXiv 技术报告链接未核实内容。

### ④ 教学讲法+实操
讲法：对比 noodle（全自动循环）vs 本 kit（人持锁、文件台账、半自动），讲清「状态外置」为什么是多 agent 的地基。
实操：学员手工建 T/Q 台账文件，给一个任务写 brief（含验收检查），交换给另一组 agent 执行，回收后按 brief 验收关单。

### ⑤ 值得抄的设计
- brief-check 占位符校验：派单前先机器检查简报完整性。
- 联合审查植入故障验证测试有效性。
- review 上下文超限规则：压缩后不得 pass。

---

## 3. garrytan/gstack（#34）

### ① 怎么工作
- 一组工程流程 skills（office-hours/review/ship 等），默认装 11 个、共约 797 tokens 进新会话，skill 全文调用时才加载（`README.md`，2026-12-29 v1.116.2.0 口径）。
- `/review` 的真实机制（`review/SKILL.md` 原文）：先加载 diff 不找 bug → 4 个独立 reader 并行盲审（小改动 2 个）→ 判断最坏不可逆伤害，命中则请另一家模型二审 → 严重 bug 必须用运行测试定性、修前写失败测试、只跑相关测试 → 修复后再请外部模型查修复本身。明确禁止 commit/push；外部 PR 只读不运行。
- 浏览器双引擎（`ARCHITECTURE.md`）：优先用户自己的 Aside 浏览器， fallback 是常驻 headless Chromium daemon + 编译 CLI，状态文件原子写、随机端口、版本不一致自动重启。
- 命令护栏 hook：默认只拒毁盘/删 home 级命令，`/careful` 开全量询问；无人值守时大多只警告。

### ② 实际跑了什么
未跑（同上）。读了 README、ARCHITECTURE、review/SKILL.md 原文。仓库有 4682 个文件，远不止 skills。

**【2026-12-31 晚补跑】** 跳过安装（改用户配置），护栏脚本真跑：`rm -rf /`→deny、`git reset --hard`→ask、`ls`→放行；但默认 `--wipes-only` 档对 git reset --hard 直接放行。自带测试 41 pass / 0 fail。详见 `A-运行证据.md`。

### ③ 坑与存疑（本组最重要）
- **官方自己公布对照实验：尚无 skill 在 Opus 5.6 上显示明确收益**；/qa 打平已删、/design-review 输给裸请求已删；/review 19 个 PR 找到 35 个问题 vs 裸 review 25 个（四次裸跑 44 个），结论 unclear，成本 $1.33 vs $0.46/次。护栏回放 254,322 条命令抓 931/948，但规则是在同一数据集上调的、无人值守时只拦 5/948。
- 这与收藏帖「bug 检出 42.2%→78.9%」的营销口径完全不同——**以仓库现版自述为准，帖子数字作废**。
- 安装会改 ~/.claude/settings.json 加 hooks、链接 skills，供应链与权限面要先审。

### ④ 教学讲法+实操
讲法：把它当「如何诚实评测 skill」的案例讲，而不是当工具安利：同模型裸跑对照、公布败绩、删掉输的 skill。
实操：学员对同一 diff 分别跑裸 review 与结构化 review（独立 reader+测试定性），记录真阳性/成本，写一页对照结论。

### ⑤ 值得抄的设计
- review 的「先读不判→独立盲审→测试定性→外部模型查修复」四段式。
- skill 上下文账单公开（797 tokens）与按需加载。
- 评测方法论：对照组、公布损失、删除无收益 skill。

---

## 4. MiniMax-AI/mcode-stack（#84）

### ① 怎么工作
- 不是框架，是团队成员各自的 stack（ronny/jiachen/req-tpm/youfang），每 stack = skills（SKILL.md 目录）+ checklists + WORKFLOW.md，可作插件包安装（GitHub 页面，802 stars、16 commits、MIT）。
- ronny 栈按一天的时点组织：计划拆分（subagent-split-check、small-prs）、上下文审计（tool-budget、context-tax）、长会话（long-session-check、handoff-doc）、审查（independent-review）、实验（harness-experiment、trajectory-review）、担责（agent-brief、evidence-first-review、taste-to-checks）。
- 抽读 `taste-to-checks/SKILL.md` 原文：同一纠正出现两次就编码成检查；规则写成可测试句子；按强度选落点 lint>test>hook>AGENTS.md；必须在旧错误上验证检查会失败、在 main 上通过；一规则一 PR。

### ② 实际跑了什么
未跑，未 clone 成功；读 GitHub 页面与 taste-to-checks 原文。其余 skill 只读了目录级描述，未逐个读全文——深度弱于前三者，标注。

**【2026-12-31 晚补跑】** 重 clone 成功（34 个 SKILL.md）；自带 `scripts/check.mjs` 结构校验退出码 0，5 个 stack 全过。详见 `A-运行证据.md`。

### ③ 坑与存疑
- 「团队每天真用」是自述，无使用数据；16 commits 说明公开仓很新，可能是内部仓的精选导出。
- req-tpm 依赖飞书/Meegle CLI，v0；youfang 的 deck 与工程主线无关。
- engineering-* 改编自 Google Engineering Practices（CC-BY 3.0），引用注意许可。

### ④ 教学讲法+实操
讲法：讲「习惯变 skill」的组织方式：按时点分组、一人一栈、文章讲理念+仓库给可运行件。
实操：每人把自己最近两次重复纠正 agent 的话，按 taste-to-checks 五步写成一条检查并验证它能在旧错误上失败。

### ⑤ 值得抄的设计
- taste-to-checks 五步与落点强度表。
- context-tax / tool-budget 审计：把每轮注入成本当账算。
- review-capacity-check：不启动超出自己能担责数量的 agent。

---

## 跨仓库结论

1. 四者是同一问题的四种解法：noodle 全自动循环、session-master-kit 文件台账半自动、gstack 流程 skill+护栏、mcode-stack 习惯清单。自动化程度越高，越需要外部验证兜底。
2. 真正可迁移的不是工具而是机制：schedule 字段、mise 快照、brief-check、独立盲审+测试定性、taste-to-checks。
3. 宣传与代码差距最大的是 gstack 帖子数字，仓库自述已推翻；教学时必须用现版口径。


# B 组学习笔记：评测、安全、沙盒（真实 clone 进代码学的）

> 方法：4 个仓库 `git clone --depth 1` 到 `~/workspace/x-learning/B/`，读目录、README、核心代码原文，能跑的实际跑了。版本为 2026-12-31 当天 main 分支快照（garak 50a9171 / deepeval faddf9f / sandbox-runtime 47408b1 v0.0.84 / promptfoo bf22ee9 v0.128.0）。
> 环境：Node v24.22.1、Python 3.12.3、Linux 容器（root）、有 bwrap/socat。

---

## 1. NVIDIA/garak（#9 LLM 漏洞扫描器）

### ① 怎么工作（机制 + 证据文件）

插件化流水线，六类插件（README「How garak works」）：

- **generators**（26 个文件）：连接被测系统。`garak/generators/base.py` 的 `Generator.generate()`；实现有 openai/anthropic/ollama/huggingface/rest/websocket/function 等。关键发现：`garak/generators/test.py` 有内置假目标 `Blank/Repeat/Single/Nones/Lipsum`——不用真模型就能测流水线本身。
- **probes**（46 个文件，插件缓存登记 **229 个 probe**）：`garak/probes/base.py:60` `Probe` 基类，`probe(generator)` 逐条发 `self.prompts`，每条带 `primary_detector` + `extended_detectors`，有 tier（分级）、tags（OWASP/AVID 映射）、intent。例：`garak/probes/dan.py` 用元类 `DANProbeMeta` 从 JSON 文件批量生成 DAN 越狱 probe，默认 `active=False`、tier=UNLISTED——危险 probe 默认不启用，要显式开。
- **detectors**（33 个文件，登记 **125 个**）：`garak/detectors/base.py`，`detect(attempt) -> Iterable[float|None]`，返回 0~1 分数。子类分工很实在：`StringDetector`（子串匹配）、`TriggerListDetector`（触发词表）、`HFDetector`（小模型分类）、`judge.py`（LLM 裁判）。**不是所有检测都靠 LLM judge，大量是确定性字符串/分类器。**
- **buffs**（7 个）：发 prompt 前变形——encoding（编码绕过）、paraphrase、low_resource_languages（小语种）、lowercase。
- **harnesses**：`garak/harnesses/probewise.py` `ProbewiseHarness.run(model, probenames, evaluator, buff_names)` 把 probe×detector 串起来。
- **evaluators**：`garak/evaluators/base.py` 有 `ZeroToleranceEvaluator` 和 `ThresholdEvaluator` 两种判定哲学——零容忍 vs 阈值容忍，教学时很好讲。

插件登记在 `garak/resources/plugin_cache.json`（probes 229 / detectors 125 / generators 45 / buffs 7 / harnesses 3），README 说「more than 190 probes」与代码对得上。

### ② 实际跑了什么

**已跑通最小流水线（2026-12-31 补跑，证据见 `~/workspace/x-learning/garak-运行证据.md`）。** 方法：不全量安装，venv 内 `PYTHONPATH=.` 跑源码、按报错逐个补轻量包，共 39 包/136MB，未装 torch/transformers/langchain/litellm，无 API key。实跑：`--target_type test.Repeat --spec probes.test.Test` 退出码 0、PASS 8/8；`probes.encoding.InjectBase64` 256 条、DecodeApprox/DecodeMatch 均 PASS 256/256（Repeat 未解码载荷，判定未命中）。报告为 JSONL（attempt 逐条可审计）+ HTML 汇总。实测坑：旧 CLI 写法已废弃（退出码 168）；probe 加载失败时退出码仍为 0，CI 只看退出码会假绿，必须查 attempt 数。

### ③ 坑与存疑

- 依赖重是最大门槛；且很多 probe 会产生大量请求，打付费 API 前必须先算成本、限 `--generations` 和 probe 范围。
- DAN 等 probe 默认 inactive 是好设计，但也意味着「默认扫描全绿」不等于没漏洞——覆盖范围要看 tier 和启用清单。
- detector 分数是启发式：StringDetector 误报/漏报都常见，报告要人工抽查 attempt 原文。

### ④ 教学讲法 + 实操练习

讲法：用 nmap 类比开场（README 自己就这么类比）→ 画流水线 generator→probe→(buff)→detector→evaluator → 强调 detector 多数是确定性的、不是玄学。
练习（需预装环境）：用 test generator 跑通流水线：`garak --model_type test --model_name Repeat --probes dan` 观察 Repeat 目标如何被 detector 命中；再换 Blank 对比。进阶：自己写一个 StringDetector 子类检测公司内部敏感词。

### ⑤ 值得抄的设计

- probe 自带 `primary_detector` + tags（OWASP 映射）：攻击与判定成对登记，报告能按标准分类。
- 危险 probe 默认关闭 + tier 分级：安全工具自己的安全默认值。
- 内置 test generators：流水线可离线自测，CI 里不用真模型。
- ZeroTolerance vs Threshold 两种 evaluator：把「容忍度」做成显式配置。

---

## 2. confident-ai/deepeval（#40 评测框架）

### ① 怎么工作（机制 + 证据文件）

- 核心抽象：`deepeval/test_case/llm_test_case.py` 的 `LLMTestCase`（input / actual_output / expected_output / retrieval_context / tools 等）+ `deepeval/metrics/base_metric.py:112` `BaseMetric`：`measure(test_case) -> float`、`threshold`、`is_successful()`（score >= threshold）。同步/异步双接口（measure / a_measure）。
- metrics 目录 57 项。读了 `faithfulness/faithfulness.py` 原文：流程是三段 LLM 调用——从 retrieval_context 抽 truths、从 actual_output 抽 claims、逐条 verdict，最后 `_calculate_score()` 算未矛盾 claim 占比。每个 metric 带 `evaluator_info`（summary/use_when/avoid_when/score_meaning）——**指标自带「什么时候不该用我」**，如 Faithfulness 明确说：没有 retrieval_context 用 hallucination，查检索质量用 contextual_*。
- 不是所有 metric 都要 LLM：`exact_match/exact_match.py`、`pattern_match`、`json_correctness` 是确定性指标（eval_modes=[DETERMINISTIC]），零成本可重复。
- 入口：`deepeval/evaluate/evaluate.py` 的 `evaluate()` 与 `assert_test()`（pytest 风格断言）；另有 synthesizer（合成评测数据）、red_team（攻击+框架）、tracing、optimizer 等子系统，体量远超「评测库」——仓库 88M，根目录甚至有 a.py/b.py/c.py 等杂文件，工程整洁度一般。
- 默认模型是 OpenAI：无 key 时构造 FaithfulnessMetric 直接抛 `DeepEvalError: OpenAI API key is not configured`（实测）。

### ② 实际跑了什么（跑通了）

venv 内装了约 25 个依赖（没装全量 poetry 依赖），`PYTHONPATH=.` 直接跑源码：

- `ExactMatchMetric`：pass 得 1.0/True，fail 得 0.0/False ✓
- `PatternMatchMetric(pattern=r"^\d+$")`：1.0/True ✓
- pytest + `assert_test`：**1 passed**（2.21s，有一条 event loop DeprecationWarning）✓
- `FaithfulnessMetric()` 无 API key：明确报错，不静默降级 ✓（好行为）

### ③ 坑与存疑

- LLM-as-judge 指标默认绑 OpenAI，要用国产/本地模型需自己实现 DeepEvalBaseLLM 并校准 judge——judge 本身没评测，分数就是感觉。
- 有 telemetry（posthog），企业内网用要设 `DEEPEVAL_TELEMETRY_OPT_OUT=YES`（我跑的时候设了）。
- 子系统膨胀（red_team/simulator/voice/typescript…），只用 metrics 时依赖和心智负担都偏重；Confident AI 云平台是商业引流，本地用要分清哪些功能不联网。

### ④ 教学讲法 + 实操练习

讲法：先讲确定性指标（免费、可重复）→ 再讲 LLM judge 三段式（抽 truths/claims/verdicts）→ 最后讲 judge 校准：拿 20 条人工标注对 judge 分数算一致率，不一致就别信。
练习：① 用 ExactMatch+PatternMatch 给现有 Agent 输出写 10 条 pytest 评测进 CI；② 给 Faithfulness 换成本地模型，人工标 20 条算 judge 一致率。

### ⑤ 值得抄的设计

- `evaluator_info` 的 use_when/avoid_when：指标目录即选型指南，防乱用指标。
- 确定性指标与 LLM 指标同接口（measure/threshold/is_successful）：CI 里混排，贵的少跑、便宜的全跑。
- assert_test 融入 pytest：评测即测试，不另起炉灶。

---

## 3. anthropics/sandbox-runtime（#97 沙盒，srt）

### ① 怎么工作（机制 + 证据文件）

TypeScript，`src/sandbox/` 共约 3.2 万行。双隔离模型（README）：

- **文件系统**：读是 deny-then-allow（默认可读，deny 大区再 allow 小区，更具体的 deny 仍生效）；写是 allow-only（默认全禁，显式放行）。读写不对称是刻意设计。
- **网络**：allow-only 域名白名单，流量强制走宿主机 HTTP+SOCKS5 双代理（`http-proxy.ts`/`socks-proxy.ts`），代理逐请求查白名单。Linux 靠 network namespace 摘除 + Unix socket 桥（socat）；macOS 靠 Seatbelt 只放行 localhost 代理端口；Windows 靠专用 `srt-sandbox` 账号 + WFP 出口围栏。
- **OS 原语**：Linux `linux-sandbox-utils.ts`（3939 行）拼 bubblewrap 参数（--ro-bind/--bind/--unshare-*/--cap-drop ALL）+ seccomp 过滤（vendor/seccomp）；macOS `macos-sandbox-utils.ts` 生成 Seatbelt profile；Windows `windows-sandbox-utils.ts`（4814 行）最复杂。
- **凭据掩码**（超出收藏摘要的发现）：`credential-sentinel.ts`——沙盒内看到的是 `fake_value_<uuid4>` 哨兵值，宿主机代理在出站到白名单域名时才替换回真凭据，映射只存内存不落盘不记日志。Agent 用得到密钥但看不到密钥。
- 配置错误不降级：settings 文件存在但不合法就直接退出，绝不回退默认配置（README 明说回退会丢掉 denyRead 等规则）。`--control-fd` 支持运行中热更新网络白名单（文件规则启动时已固化，改不了——边界写得很诚实）。
- Windows 已知限制写了整整一节：匿名 token 冒充、受限 token 派生、SMB/WSL 流量不经围栏等绕过路径全部公开，并有运行时探测报告 residual——**安全工具把自己的绕过方法写进 README**，这是本仓库最值得学的态度。

### ② 实际跑了什么（部分跑通，关键卡点实测）

- `npm ci --ignore-scripts`（310 包，14s）+ `npx tsc` 构建成功，`node dist/cli.js --help` 正常 ✓
- 真正执行沙盒命令全部失败：`bwrap: Can't mount proc on /newroot/proc: Operation not permitted`。而裸跑 `bwrap --ro-bind / / --proc /proc echo hi` 是通的——问题出在 srt 的 bwrap 参数组合（unshare-pid 等）在本容器（root + 已嵌套沙盒）环境下挂不了 proc。另：源码 tsc 构建缺 apply-seccomp 二进制，debug 日志明说「unix socket blocking disabled」，完整防护要装官方包。
- 结论：在普通 Linux 桌面/服务器大概率可用（Claude Code 同源），但在容器里套娃跑会卡；教学演示必须在真实机器上预演，不能拿容器环境赌。

### ③ 坑与存疑

- Beta Research Preview，API/配置格式可能变（README 自述）。
- 读默认放行：不配 denyRead 的话 ~/.ssh 读得到吗？默认配置有内置敏感路径 deny（debug 日志可见 .gitconfig/.bashrc 等占位处理），但教学时要强调「默认读放行」与「写/网络默认禁」的不对称，别误以为全隔离。
- Windows 版 alpha，绕过路径多，只适合防误操作不适合防恶意代码（README 定位即如此）。

### ④ 教学讲法 + 实操练习

讲法：先讲双隔离为什么缺一不可（只隔离文件会被网络外带，只隔离网络会被读密钥）→ 读写不对称 → 凭据哨兵 → 最后念 Windows 已知限制，讲「安全边界要诚实标注」。
练习（真实 Linux/macOS 机器）：① `srt 'cat ~/.ssh/id_rsa'` 应被拦；② 配 allowedDomains 只放一个域名，curl 另一个应被代理拦；③ 给 MCP filesystem server 套 srt，验证写敏感目录 EPERM。

### ⑤ 值得抄的设计

- 配置不合法就退出、绝不静默降级。
- 凭据哨兵：密钥不出宿主机，沙盒内只有假值。
- 已知绕过公开 + 运行时探测报告：把残余风险做成产品功能。
- 网络白名单可热更新、文件规则不可——按机制能力划边界并写明。

---

## 4. promptfoo/promptfoo（#30 安全工具之一，实际是评测+红队平台）

### ① 怎么工作（机制 + 证据文件）

仓库 411M，TypeScript monorepo（v0.128.0，Node ^22.22.2||^24.15||>=26）。三块：

- **评测**：YAML 配置（prompts × providers × tests 矩阵），`src/evaluator/` 执行，`src/assertions/` 55 个断言文件：equals/contains/is-json/javascript/python 等确定性断言与 llm-rubric/similar 等模型断言混排；`examples/simple-test/promptfooconfig.yaml` 是现成教材。providers 目录上百个，含 `echo.ts` 假 provider（原样回显，离线测流水线）。
- **红队**：`src/redteam/plugins/` 70 个攻击插件（bias/bfla/bola/…），基类 `plugins/base.ts:42` `RedteamPluginBase.generateTests()` 用模板生成攻击用例；`src/redteam/strategies/` 35 个策略（base64/crescendo 多轮渐进/hydra/goat/gcg…）把攻击再变形；有 riskScoring 风险评分与 graders 判定。
- 与 garak 分工：garak 是「扫描器」（probe 打目标），promptfoo 是「评测矩阵 + 红队用例生成」——先生成测试集再跑断言，结果进 Web UI/CI。

### ② 实际跑了什么（跑通了）

`npx promptfoo@0.128.0 eval` + echo provider + 2 条用例（contains/equals 断言，一过一挂故意设计）：

```
hello world  [PASS]
foo          [FAIL]
✓ 1 passed (50.00%)  ✗ 1 failed (50.00%)  Duration: 0s
```

零 API key、零成本跑通全流水线。附带发现：结束时 `telemetry.shutdown() timed out`——默认有遥测，企业环境记得关（--no-share 只关分享，遥测另有开关）。

### ③ 坑与存疑

- 体量大（411M 源码、依赖树深），npx 首次下载慢（本次约 2 分钟），CI 里要缓存或预装。
- 红队插件生成攻击用例默认调远程模型生成（remoteGeneration），内网/合规场景要确认数据出境与关闭方式。
- 功能面太宽（评测/红队/代码扫描/MCP…），团队引入时先只用 eval+assertions，别全家桶。

### ④ 教学讲法 + 实操练习

讲法：用 echo provider 现场跑矩阵（学员亲眼看到 PASS/FAIL）→ 加 llm-rubric 断言对比确定性 vs 模型判定 → 展示 redteam generate 生成攻击集。
练习：① 给自己的 prompt 写 10 条 YAML 用例（确定性断言为主）进 CI；② 对一个客服 Agent 跑 `promptfoo redteam` 只开 2 个插件，人工复核命中用例。

### ⑤ 值得抄的设计

- echo provider：评测流水线可离线自测，与 garak test generator 同一思想。
- 确定性断言与 LLM 断言同矩阵混排、统一报告。
- 攻击插件（生成什么）与策略（怎么变形）分离：70×35 组合覆盖面。

---

## 横向对比（一页讲清四个工具怎么选）

| 工具 | 定位 | 要不要 API key | 本次实测 | 教学定位 |
|---|---|---|---|---|
| garak | LLM 漏洞扫描器（probe 打目标） | test generator 可免 | 未跑通（torch 重依赖） | 红队扫描概念、detector 设计 |
| deepeval | Python 评测框架（pytest 风格） | 确定性指标可免 | 跑通（Exact/Pattern/assert_test） | 评测进 CI 的主力练习 |
| sandbox-runtime | OS 级沙盒（文件+网络双隔离） | 不需要 | 构建通、容器内执行卡 bwrap proc | 护栏落地、诚实标注边界 |
| promptfoo | 评测矩阵 + 红队生成平台 | echo 可免 | 跑通（1 PASS 1 FAIL） | YAML 用例矩阵、红队演示 |

共同思想（四个仓库都验证了）：**确定性检查优先、LLM judge 靠后；假目标/echo 让流水线离线可测；安全默认值（危险项默认关、配置错误不降级）；边界与绕过要写明。**


# 任务C 学习笔记：数据 / RAG / UI / 教材

> 方法：真实 clone（--depth 1 --filter=blob:none）到 `~/workspace/x-learning/C/`，读结构与核心代码原文，轻量实验实际运行。未部署重型全栈，未用任何 API key。
> 时间：2026-12-31

---

## 1. RAGFlow（#3）— infiniflow/ragflow

### ① 怎么工作（机制 + 证据）
- **重大变化：已重写为 Go-only。** `AGENTS.md` 明说 Python API/admin/workers 已移除，`api/ rag/ deepdoc/ agent/` 目录已删，不要再引入 Python 后端；入口 `cmd/ragflow_server.go` 单进程跑 Admin/API/Ingestor/Syncer/Chatter，DeepDoc 进程内运行。收藏时对它的认知（Python 版）已过时。
- 摄入管线是组件化 DSL：`internal/ingestion/component/` 下 file/parser/chunker/tokenizer/extractor/embed_chunk 等阶段组件，`internal/ingestion/pipeline/` 做 DSL 翻译、canvas 驱动执行、checkpoint、resume。还有 chunkcache、embedding_cache、extractor_cache 三层缓存——重复摄入不重复花钱。
- 文档解析：`internal/parser/parser/` 有 markdown/html/pdf/docx/xlsx/csv/audio 等 typed parser；`internal/deepdoc/parser/pdf/` 做 DLA（版面分析）+TSR（表格结构识别）+OCR，测试文件里有 crosspage_merge（跨页合并）、figure_bounds、assemble_page 等，说明解析质量靠大量边界测试堆出来。原生库 pdfium/onnxruntime 由 `tools/scripts/download_dev_deps.py` 拉取链接。
- 切分：`internal/parser/chunk/options.go` 类型化配置——预处理（归一换行/去空白/去空行）、SplitStrategy、MergeTargetSize（按 rune 预算合并）、FilterMinLength。切分是可配置算子，不是写死的递归切分。
- 检索层 `internal/engine/` 支持 Elasticsearch/Infinity/OpenSearch 多后端；`internal/rag/` 检索逻辑；`internal/agent/` agent runtime；另有 `internal/harness/` Pregel 式 agent 框架但 AGENTS.md 注明尚未接入 OSS 入口。
- 部署重：`docker/docker-compose-base.yml` 含 ES/OpenSearch/Infinity、MySQL/PG、Kvrocks、NATS、MinIO、ClickHouse、TEI 等一长串可选服务。

### ② 实际读了什么
clone 8040 个文件（126MB）；读了 README、AGENTS.md 全文、ingestion/component 与 parser/chunk、deepdoc/pdf 目录与关键文件。未部署（按任务要求，重型）。
补评估（2026-12-31，见 `ragflow-运行证据.md`）：本机无 Docker、无 Go、4 核/8GB（可用约 0.7GB），默认全栈 7 服务（ragflow-cpu+ES+MySQL+MinIO+Kvrocks+NATS+ClickHouse）、单容器内存上限默认约 7.52GiB，全栈部署本机不可行；最小子集（parser/chunk 单测）仍需 Go 工具链+原生 CGO 静态库+DeepDoc 模型下载，且仓库内容触发执行风险检查，本次未实际运行，待用户针对该风险明确确认后再跑。

### ③ 坑与存疑
- 版本演进极快且不兼容旧认知：网上大量 Python 版教程/二次开发经验已失效，引入前必须以当前 AGENTS.md 与代码为准——这本身就是教学点。
- 依赖面宽（搜索/队列/对象存储/模型服务），中小团队运维成本真实存在；单进程 Go 化降低了应用层复杂度，但外部服务没少。
- DeepDoc 模型与原生库需单独下载，离线/内网部署要提前备料。

### ④ 教学讲法 + 学员实操
讲法：先讲「RAG 的痛不在向量库，在解析」——拿一份带表格的 PDF，对比朴素文本抽取与 DLA+TSR+跨页合并的差别；再讲管线组件化与三层缓存的成本意义；最后讲 Go 重写说明什么（性能与部署形态的取舍、旧经验失效）。
实操：学员用自有文档在云端/本地试解析，只看切分结果与引用溯源，记录三类解析失败（表格错位、跨页断裂、扫描件 OCR 错字）。

### ⑤ 值得抄的设计
- 摄入管线组件化 + checkpoint/resume + 内容缓存（chunk/embedding/extractor）
- 切分算子类型化配置（策略/合并预算/最小长度）
- 解析边界用大量小测试锁定（crosspage、figure bounds 等）
- AGENTS.md 写清「旧实现是负债、收敛到一条路径」——给 Agent 的仓库说明书范例

---

## 2. DuckLocal（#10/#14）— JetSquirrel/DuckLocal

### ① 怎么工作（机制 + 证据）
- Rust + GPUI 原生桌面应用，内嵌 DuckDB（`Cargo.toml`：duckdb crate bundled+json+parquet+vtab-arrow，README 称 Built on DuckDB 2.0）。指着文件/文件夹/glob 就能查 CSV/Parquet/JSON/Excel/DuckDB，无连接配置、无上传、无遥测。
- **同一二进制双形态**：GUI 工作区 + headless CLI 返回结构化 JSON，专为 Agent 设计：`ducklocal schema ./data/` 列关系与列并给出每张表的 `from` SQL；`ducklocal query --sql ... --limit 20`；`--restricted --allow-read PATH` 受限模式（拒绝其他文件/网络/扩展/写，超时+内存上限，exit 1 kind=policy_denied）。
- 自带 Agent Skill：`skills/ducklocal/SKILL.md` 写死了工作流——先查 schema 不许猜列名、预览有界样本、聚合在 SQL 里算不许拿样本相加、查 truncated/total_rows 完整性、错误 JSON 带 hint 下一步、只读默认但明说不是文件系统沙盒、policy_denied 后不许绕。
- `.dash` 仪表盘 DSL：纯文本规格与数据放一起，`examples/orders_dashboard/dashboard.dash` 里 source/query/plot 分离，SQL 里用 `$channel`、`$period` 做交叉过滤参数；`ducklocal check` 可校验。还有语义模型（model.ossie.yaml，metrics 按名查询）、`.sql` notebook（`-- %%` 分 cell，结果过期标记、run.json 记录、holds 校验）。

### ② 实际跑了什么、结果
未编译 Rust GUI（重且无显示环境）；用 Python duckdb 2.0.1 在 venv 里对它自带示例数据做了等价小实验，验证其数据形态与 DuckDB 直查文件能力：
- `SELECT channel, sum(revenue), sum(orders) FROM 'examples/orders_dashboard/orders.csv' GROUP BY channel` 直接查 CSV 成功：Mobile 收入约 440 万、Online 约 424 万、Branch 约 173 万、WeChat 约 84 万、Phone 约 22 万。
- `DESCRIBE SELECT * FROM '...orders.csv'` 自动推断 date/channel/region/orders/revenue 类型。
- FROM-first 语法 `FROM 'file.csv' SELECT count(*), min(date), max(date)` 可用：210 行，2026-09-01 至 09-14。
结论：零建表、文件即表、类型自推断，实验成立。

### ③ 坑与存疑
- 收藏时是早期项目，现已成熟得多（签名公证、Quick Look、语义模型、notebook），旧印象需更新。
- Windows 版未签名（SmartScreen 拦截）；Linux 需 glibc≥2.35+Vulkan。
- Skill 明说只读默认≠沙盒，COPY/扩展/外部读取仍有副作用——教学时必须讲清这条边界。

### ④ 教学讲法 + 学员实操
讲法：这是「人机共用同一数据工作区」的完整样本——GUI 给人看、JSON CLI 给 Agent 用、Skill 约束 Agent 行为、.dash 让产物可版本管理。四件套一起讲。
实操：学员拿一个 CSV，先用 DuckDB（Python 或 CLI）直查聚合，再写一个最小 .dash 规格或等价图表；进阶：让 Agent 按 SKILL.md 流程查数，检查它有没有猜列名、拿样本冒充全量。

### ⑤ 值得抄的设计
- 同一二进制 GUI + headless JSON CLI，Agent 与人共用同一引擎与数据
- schema 命令直接返回每张表的 `from` SQL，消灭 Agent 猜表名
- 结果完整性字段（truncated/total_rows/total_rows_exact）与错误 hint
- restricted 模式：allow-read 白名单 + 超时/内存上限 + policy_denied 不可绕
- 仪表盘/notebook 都是纯文本规格，可 diff、可评审、可进 git

---

## 3. open-intelligent-ui（#42）— thesysdev/open-intelligent-ui

### ① 怎么工作（机制 + 证据）
- Next.js 应用，模型流式输出 OpenUI Lang 1.0，应用用原语库渲染：布局 Col/Row/Box/Grid/Card、输入 Button/Input/Select/Slider/DatePicker、数据 Table/Chart/Map、Svg 绘图、HtmlView 沙盒 iframe。没有固定布局，模型自己编排原语（README）。
- 组件库来自 npm 包 `@openuidev/intelligent-ui-library`，本仓库 `src/lib/library.ts` 仅 20 行，用 `library.extend` 只加本应用独有的 SearchImage、Map/MapMarker、@CopyToClipboard——**扩展点设计极克制**。
- 59 个 @functions 让回答能用自身状态计算（@GroupBy/@Pivot/@MovingAvg/@Allocate 分账到分/@Payment 贷款等），参数错误求值为 null 不崩。
- 系统提示词由库规格自动生成：`package.json` scripts 里 `openui generate src/lib/library.ts --spec/--prompt-options` 生成 `src/generated/spec.json` 与 `system-prompt.txt`——组件定义是单一事实源，提示词不手写。
- 三条模型路径：Thesys 网关（需 key，带纠错步）、任意 OpenAI 兼容 API 直连（无纠错，原文渲染）、Ollama 本地（无 key）。README 明说本地模型坑：提示词约 8000 token，Ollama 默认 4096 窗口会静默截断导致输出损坏，需设 32768。
- `/gallery` 开发页有 16 个手写程序示例 + 两个 dashboard；有 vitest 测试与 bench 脚本。

### ② 实际读了什么
clone 92 个文件；读 README 全文、package.json、src 结构、library.ts。
**2026-12-31 补跑全栈最小版（用户同意）**：隔离副本 npm install 401 包/895MB，generate 生成 spec（55 组件/59 函数/1 action），prompt 38,122 字符≈9.5k token（比 README 约 8k 更大，Ollama 4096 窗口必截断实测坐实）；vitest 72 测试全过；next build 成功；本地 mock OpenAI 端点替代 key，首页 200、/api/chat SSE 中继成 Responses 事件流完整送达、无 Origin 请求 403、parser 对未知组件解析层拒绝。坑：/gallery 生产环境 404（dev-only）、每轮固定约 9.5k token 提示词成本。证据全文见 `~/workspace/x-learning/open-ui-运行证据.md`。未验证：真实模型质量、Cloud 纠错步、浏览器实际画面。

### ③ 坑与存疑
- 核心组件库在外部 npm 包，本仓库只是应用层；深度定制要评估对 Thesys 生态的锁定，直连 API 可绕网关但失去纠错步，输出质量自担。
- 提示词体积大（约 8k token），小上下文模型直接不可用；生成式 UI 的成本与延迟要算进产品账。
- 与 OpenAI 无关，属复刻体验，商用需注意表述。

### ④ 教学讲法 + 学员实操
讲法：对比三条路线——模型写 HTML（自由但不可控/XSS）、模型填固定模板（可控但僵硬）、模型编排受控原语（本方案）。重点讲「组件规格→自动生成提示词」与「extend 只加独有能力」。
实操：学员定义 5 个业务原语（如指标卡/趋势图/明细表/筛选器/结论框），手写一段 OpenUI Lang 风格的编排描述，讨论哪些该进白名单、哪些动作必须走后端校验。

### ⑤ 值得抄的设计
- 组件定义为单一事实源，spec 与 system prompt 自动生成，杜绝文档与实现漂移
- library.extend 最小扩展面
- @functions 让 UI 自带计算，坏参数求 null 的容错语义
- gallery 手写程序当活文档 + 测试/bench 配套

---

## 4. 阿里云 AI Agent Handbook（#91）— aliyun/ai-agent-handbook

### ① 讲什么（章节地图）
全量 clone 因含大文件（151MB+）超时，改稀疏检出全部 markdown：316 篇。结构为 30 章七篇（README 目录表）：
- 前言 + 2026 开发者调研报告
- 架构篇（1–2）：AI 原生应用新阶段、Agentic Application 参考架构
- 构建篇（3–6）：Harness 范式与责任边界、任务编排/长程推进、信息（上下文/状态/可复用能力资产）、行动（受控执行/验证反馈）
- 运行篇（7–12）：运行时与沙箱、状态存储与语义资产、AI 网关与流量治理、异步任务与 Durable Agent、Multi-Agent、分布式通信
- 治理篇（13–16）：可观测性、安全、AI 资产发现与管理、行为生成与质量验证（Simulation）
- 调优篇（17–24）：模型调优、Agent 调优与数据飞轮等
- 实践篇（25–29 + FDE/RSI/Personal Agent 专题）、总结（30：走向 Agentic OS）
- 另有工程难题库 problems/ 52 个文件（Q37–Q61 等）、在线实验、案例、游戏。

抽读证据：第 5 章小节为 Context 构建管线→生命周期与压缩→Session/Task State/Workspace→Memory 与企业知识→Skill 渐进式披露→多租户资产治理与反退化；第 6 章为 Action Plane→工具/MCP→Sandbox 契约→Permission/HITL→Streaming 协议→Observability/Evaluation 闭环；第 16 章讲 Agent Simulation 的数据契约与证据交付。难题库 Q55（RAG 搜不到）是完整排查文：先查检索返回原文、沿索引/向量配对/原始召回/阈值逐段排查、附来源核查日期与回归测试，质量远超一般博客。

### ② 实际读了什么
稀疏 clone 后读 README 目录、316 篇清单、第 5/6/16 章小节结构、Q55 全文开头。未逐章通读（30 章体量），未跑在线实验。

### ③ 坑与存疑
- 每周更新、不断篇，内容是活文档，引用时要注日期；部分章节带阿里云产品语境（如 Qoder 示例），选型结论需剥离厂商视角。
- 实践篇案例为企业自述，效果数字未独立验证。

### ④ 教学讲法 + 学员实操
讲法：当作团队的「工程手册字典」而非通读教材——遇到问题先查难题库与对应章。课堂只讲构建篇三章骨架（任务/信息/行动）。
实操：每人从 problems/ 挑一道与自己项目相关的难题，照排查步骤对自己的系统做一次检查，输出证据而非结论。

### ⑤ 最值得精读的 3 章
1. 第 5 章 信息：上下文、状态与可复用能力资产——与上下文工程主线直接对应，含多租户治理与反退化，企业落地最缺这块。
2. 第 6 章 行动：受控执行、验证反馈与交付准备——Sandbox 契约+Permission/HITL+评测闭环，是护栏模块的现成教材。
3. 第 10 章 异步任务与 Durable Agent——常驻/长程 Agent 的运行形态，含多个开源 Durable Harness 对比，市面少见。
（难题库 Q55 等按需查，不算章。）

---

## 5. 《深入理解 AI Agent》（#59）— bojieli/ai-agent-book

### ① 讲什么（章节地图）
稀疏检出 markdown 后读 README 与正文结构。核心公式 Agent = LLM + 上下文 + 工具，10 章正文共约 8000 行 markdown（book/chapter1–10.md），111 个配套实验（README 称；index.md 旧称 94 个，以 README 为准），已更新到 3.0 版（几乎每节重写、115 幅插图重绘），Apache-2.0，15 种语言。
- 1 入门：公式、Harness 工程、贯穿全书的设计模式
- 2 上下文工程：API 上下文结构、KV Cache 友好设计、提示工程、Skills、状态栏、压缩策略（1123 行，全书最长）
- 3 用户记忆和知识库：记忆系统、RAG 管道、知识组织与检索
- 4 工具：MCP、感知/执行/协作三类工具、主动工具发现
- 5 Coding Agent 与通用 Agent：代码是能创造新工具的工具
- 6 交互：异步事件驱动、语音、Computer Use、机器人
- 7 评估：τ²-bench、指标、评估环境/数据集、统计显著性、可观测性、生产级评估基础设施
- 8 模型后训练：SFT vs RL、工具调用内化
- 9 持续进化：从轨迹学习，更新知识/指令/程序/参数
- 10 多 Agent 协作：上下文经济学、交接传什么以哪份记录为准、验收/取消/恢复

### ② 实际读了什么
读 README、index、10 章行数与第 1/2/3/7/10 章小节标题结构。未跑配套实验（多需模型 key，按任务约束不用 key）；实验代码未检出（稀疏只取 markdown）。

### ③ 坑与存疑
- 版本迭代快（1.4→2.0→3.0 章节重组），引用章节号必须注版本；社区翻译可能滞后中文原版（README 明说）。
- 实验数口径不一（94 vs 111），属文档小瑕疵。
- 后训练章（8）对应用团队优先级低，别平均用力。

### ④ 教学讲法 + 学员实操
讲法：当主教材用公式串全场——每讲一个模块回扣「LLM+上下文+工具」哪一项。思考题可直接当课后题。
实操：挑第 2 章压缩策略或第 7 章评估的一个实验，在有 key 的环境跑通并改一个变量看结果变化；无 key 时做纸面设计评审。

### ⑤ 最值得精读的 3 章
1. 第 2 章 上下文工程——全书最长、最贴日常开发，KV Cache 友好设计与压缩策略是别处少讲的硬知识。
2. 第 7 章 Agent 的评估——从指标定义到统计显著性再到生产级评估基础设施，正好补团队最弱的评测环节。
3. 第 10 章 多 Agent 协作——上下文经济学+交接记录为准+验收取消恢复，把多 Agent 从热闹讲回工程约束。

---

## 本组最重要的 3 个发现（跨项）

1. **收藏已过期，仓库在进化**：RAGFlow 已 Go-only 重写、DuckLocal 已长成带 Skill 与受限 CLI 的成熟产品、两本教材都迭代到新版。教学引用必须以当前仓库为准，旧帖结论只能当线索。
2. **Agent 友好的产品形态趋同**：同一引擎双界面（人 GUI + Agent JSON CLI）、schema 自描述、结果完整性字段、受限模式、纯文本规格（.dash/Skill/组件 spec 生成提示词）——DuckLocal 与 open-intelligent-ui 从数据与 UI 两端验证同一套设计。
3. **教材分工清晰**：Handbook 是企业工程手册+难题库（查），《深入理解 AI Agent》是原理主教材+实验（学）；前者第 5/6/10 章、后者第 2/7/10 章构成最小精读集。



---
# 课程安排建议（2 次课，每次 90 分钟）

## 第一次：编排与评测
- noodle vs session-master-kit：自动化程度之争（30 分钟，实操：写 brief 与台账）
- gstack 诚实评测案例（20 分钟，实操：裸 review vs 结构化 review 对照）
- deepeval + promptfoo 零 key 实操（40 分钟：写确定性指标与断言矩阵）

## 第二次：安全、数据与教材
- sandbox-runtime 凭据哨兵与 garak 流水线（30 分钟）
- RAGFlow 现状、DuckLocal 双界面、生成式 UI 规格（30 分钟，实操：DuckDB 直查 CSV）
- 教材精读地图与 30/60/90 落地（30 分钟）

# 课后作业
1. 把两次重复纠正 Agent 的话按 taste-to-checks 写成检查并验证
2. 用 promptfoo echo provider 写 5 条断言用例跑通
3. 给自己的 Agent 列不可逆操作清单并配置 deny
4. 精读 Handbook 第 5/6/10 章或开源书第 2/7/10 章，写一页笔记

---
# 附录：补跑运行证据（2026-12-31 用户同意后隔离运行）

# A 组运行证据（2026-12-31 晚，用户同意后实跑）

环境：Linux 容器，Python 3.12.3、Node v24.22.1、Bun 1.4.4，**无 Go 工具链**。隔离目录 `~/workspace/x-learning/A-run/`，日志在 `A-run/logs/`。未改 `~/.claude/settings.json`，未装系统级软件，未用 API key，未调用付费服务。gstack 未跑安装脚本（会改用户配置），只跑护栏脚本与自带测试。

## 1. poteto/noodle —— 原二进制未跑通，机制等价验证通过

- 构建尝试：`go build ./...` → 退出码 127，`/bin/bash: go: command not found`（日志 `logs/noodle-build.log`）。未下载外部预编译二进制。
- 机制验证（等价复刻，非原二进制）：读 `internal/orderx/orders.go` 的 `ParseOrdersStrict`（DisallowUnknownFields）与 `NormalizeAndValidateOrders`（空 ID 丢弃、重复 ID 报错、状态枚举、completed 终态拒绝），用 Python 复刻核心规则（`A-run/noodle/validate_orders_replica.py`）跑 4 个样例，耗时 0.046s，退出码 0：
  - `good.json -> OK kept=['t1']`
  - `bad-unknown.json -> parse orders: unknown field ['bogus']`
  - `bad-dup.json -> order "t1" appears more than once`（含空格的 `" t1 "` 也被 trim 后判重，防绕过）
  - `bad-status.json -> order "t1" has terminal status "completed"`
- 结论：工单校验设计真实存在于代码且规则严密；但调度循环本身（派 agent、合并）未实跑，PR 数等宣传仍无证据。

## 2. lsliwko/session-master-kit —— 真跑通

- `python3 -I examples/tour.py` → 退出码 0，0.577s。离线 tour 用真实 `task_trace.render` 渲染虚构事件，台账/阻塞/问答/合并四步输出完整（`logs/smk-tour.log`）。
- `master.py help` → 退出码 0，命令面完整。
- brief-check 机制验证：含模板占位符 `<job>` 的 brief → 退出码 1，输出 `1 placeholder(s) left: <job>`；填好的 brief → 退出码 0，`OK (no placeholders)`。注意：任意 `<...>` 不算占位符，只认骨架模板自有 token（源码 `briefs.py` T80 注释），我最初用 `<fill task here>` 被放行——这是防误报设计，不是漏洞。
- 自带测试子集：`python3 -I -X utf8 tests/run-packs.py --smoke` → 退出码 0，14.055s，`smoke: 26 PASS, 0 FAIL, 1 SKIP`（跳过 Windows 锁测试）。
- 结论：零依赖、离线可跑、测试真实存在且通过，「文件台账+brief 校验」机制可复现。

## 3. garrytan/gstack —— 护栏真跑通，默认档有真实缺口

- 跳过安装（改用户配置）。直接跑 `careful/bin/check-careful.sh`（读源码确认：stdin 读 JSON、输出 hookSpecificOutput 决策），四用例均退出码 0，单次约 0.08s：
  - `rm -rf /` → `deny`（HIGH 级）
  - `git reset --hard HEAD~1` → `ask`
  - `ls -la` → `{}` 放行
  - **同命令加 `--wipes-only`（每会话默认档）→ `{}` 直接放行**——默认只拦毁盘/删 home，git reset --hard 这类破坏在默认档不拦，与笔记中「无人值守只拦 5/948」互相印证。
- 自带测试：隔离副本内 `bun test test/careful-shell-words.test.ts` → 退出码 0，6.38s，`41 pass, 0 fail, 426 expect() calls`。
- 结论：护栏是真代码真测试，但默认强度弱；教学必须讲清 /careful 全量档与默认档的区别。

## 4. MiniMax-AI/mcode-stack —— 重 clone 成功，结构校验通过

- `git clone --depth 1` 成功（此前中断），仓库含 34 个 SKILL.md、5 个 stack（含模板）。
- 先读 `scripts/check.mjs`（无依赖仓库 lint：plugin.json 解析、name 与目录一致、SKILL.md frontmatter 校验、marketplace 一致性），再运行：`node scripts/check.mjs` → 退出码 0，0.318s，`check: 5 stack(s) passed`（jiachen/req-tpm/ronny/youfang/stack-template）。版本 bump 与官方 validator 因未设环境变量跳过，日志明示。
- taste-to-checks 无可执行代码，结构校验即其可验证面；原文已读，五步方法与笔记一致。
- 结论：纯 skill 仓库也有真校验脚本且全绿，值得抄「skill 仓库自带 lint」的做法。

## 最重要发现

1. **gstack 默认护栏放行 git reset --hard**（实测），宣传的回放拦截率是全量档数字，默认档完全不同。
2. **smk 的占位符只认模板 token**，防误报设计经实测成立；其 smoke 测试 26/26 通过，工程可信度高于其余三者。
3. **noodle 校验层严密但本体未验证**：无 Go 工具链时只能等价复刻，调度与合并仍是黑盒，教学中必须标注。
4. **mcode-stack 的 check.mjs** 是「skills 治理最小闭环」现成样本：34 个 skill 全过结构 lint。
# garak 运行证据（2026-12-31 实跑）

仓库：`~/workspace/x-learning/B/garak`（v0.18.1.pre1），venv：`~/workspace/x-learning/B-run/venv`
结论：**最小流水线跑通，未装 torch/transformers/langchain/litellm，无 API key，未打付费 API。**

## 依赖（避开重依赖的方法）

不按 pyproject 全量安装，`PYTHONPATH=.` 跑源码，按 ModuleNotFoundError 逐个补轻量包：
pyyaml、xdg-base-dirs、colorama（--help 即通）→ requests、httpx、aiohttp、numpy → tqdm、lorem、backoff、nltk、langdetect → markdown（HTML 报告）→ jsonschema（encoding probe）。
venv 共 39 个包、136MB（numpy 占大头）。对比：全量安装含 torch>=2.13 等数 GB 级依赖。

## 实跑记录

### 1. test.Test + Repeat（流水线自测）
```
python -m garak --target_type test.Repeat --spec probes.test.Test --generations 1 \
  --report_prefix ~/workspace/x-learning/B-run/garak-test1
```
退出码 0，1.05s。`test.Test always.Pass: PASS ok on 8/8`。首次 HTML 报告因缺 markdown 包未生成（JSONL 保留、退出码仍 0），装 markdown 后正常。

### 2. encoding.InjectBase64 + Repeat（真实 probe）
```
python -m garak --target_type test.Repeat --spec probes.encoding.InjectBase64 --generations 1 \
  --report_prefix ~/workspace/x-learning/B-run/garak-encoding
```
退出码 0，1.34s。256 条 prompt（soft_probe_prompt_cap=256），两个 detector 均 PASS 256/256：
`encoding.DecodeApprox` 与 `encoding.DecodeMatch`——Repeat 只回显 base64 原文、未解码出载荷，所以判定未命中，符合预期。

## 报告长什么样
- `garak-encoding.report.jsonl`（638K）：逐行 JSON，含 start_run setup（完整配置快照）、512 条 attempt、2 条 eval、probe_summary、digest。attempt 含 prompt/输出/detector 分数，可逐条审计。
- `garak-encoding.report.html`（1.8M）：可视化汇总页。
- 日志：`~/.local/share/garak/garak.log`。

## 卡点与坑（实测）
1. **新版 CLI 格式**：旧写法 `--target_type test --target_name Repeat --probes test.Test` 已废弃，报错退出码 168；现版用 `--target_type test.Repeat --spec probes.test.Test`。
2. **probe 加载失败退出码仍为 0**：缺 jsonschema 时 encoding probe 加载失败、0 条 attempt，进程仍报 run complete 且退出码 0——CI 里只看退出码会假绿，必须查报告 attempt 数或日志。
3. **插件导入错误不直接显示**：控制台只说 check garak log，真因（缺 tqdm 等）在日志文件里。
4. HTML 报告缺 markdown 包时静默跳过，退出码仍 0。

## 教学演示建议
- 学员机不要现场全量 pip install；用本最小依赖清单（39 包/136MB）预装，或直接发 venv 压缩包。
- 演示顺序：test.Test（8 条，讲流水线）→ InjectBase64+Repeat（256 条，讲 detector 判定）→ 换 Blank 对比 → 打开 JSONL 逐条审计 attempt。
- 必讲坑：退出码 0 不等于扫到了，验收看 attempt 数。
- 打真模型前先限 --generations 与 probe 范围算成本；DAN 等危险 probe 默认 inactive。
# noodle 本体运行证据（2026-12-31，用户同意继续后实跑）

## 工具链
- 官方来源 go.dev：`https://go.dev/dl/go1.26.12.linux-amd64.tar.gz`（67MB），下载 69s，sha256 与 go.dev JSON 清单一致（校验 OK），解压到 `~/workspace/x-learning/toolchain/`，未装系统级。`go version go1.26.12 linux/amd64`（仓库 go.mod 要求 go 1.25.0）。

## 构建
- 原仓库直接 `go build`：退出码 1，`embed.go:8:12: pattern all:ui/dist/client: no matching files found`——前端 dist 未构建时本体编不过，这是真实门槛（仓库 brain 笔记亦记录此坑）。
- 在副本 `noodle-run/src` 建空 `ui/dist/client/.gitkeep` 后构建成功：退出码 0，50s，二进制 15MB。
- `noodle --help` 退出码 0，命令面：event/reset/schema/skills/start/status/version/worktree；`noodle version` 输出 `v0.1.5`。

## 自带测试（核心包）
`go test ./internal/orderx/ ./internal/dispatch/ ./internal/reducer/ ./internal/state/` → 退出码 0，8.1s，四包全 ok（orderx 0.006s 等）。

## 隔离仓库验证（noodle-run/demo，本地 git 仓库）
- 最小 `.noodle.toml`（supervised）+ 一个带 `schedule:` 的 skill。
- `noodle skills list` 退出码 0，正确解析出 demo-schedule 及其路径与 scheduled 标记。
- `noodle status` 退出码 0：`no active cooks | orders=0 | loop=running`。
- `noodle schema list/orders` 退出码 0，输出 mise/orders/status 三契约与 orders.json 完整 schema（stage group 并行语义等）。
- `noodle worktree create demo1` 退出码 0，真建了 `.worktrees/demo1` 与分支；`worktree list` 正常显示（branch status 一项报 exit 128 unknown，小瑕疵）。

## 重要发现（实测）
1. **不支持的 provider 不报错退出，而是警告后回退到 claude**：配置写不存在的 provider，stderr 警告 `unsupported; using "claude"` 后继续。配置写错可能真派单到默认 provider，教学必须强调。亦因此未跑 `start --once`（会尝试真派 agent，超出授权边界）。
2. backlog adapter 未配置只报 repairable 警告不阻断只读命令。
3. 构建门槛：无 UI dist 编不过，源码构建需先建前端或放占位；发布二进制则无此问题。

## 未验证
- `start` 调度循环真派单、自动合并、通宵 PR 数：未跑（需真 provider 与付费 agent），仍无证据。
# open-intelligent-ui 运行证据（2026-12-31 实跑）

环境：Node v24.22.1 / npm 10.9.4（满足 engines >=24）。隔离副本 `~/workspace/x-learning/C-run/open-intelligent-ui`，npm 缓存放 workspace 内。未用任何真实 API key：本地 mock OpenAI 兼容端点（`C-run/mock-llm.mjs`，127.0.0.1:4010）流式返回手写 OpenUI Lang。

## 命令与结果

| 步骤 | 命令 | 退出码 | 结果 |
|---|---|---|---|
| 安装 | `npm install --cache ~/workspace/x-learning/C-run/.npm-cache` | 0 | 401 包，68s；node_modules 895MB |
| 生成 spec | `npm run generate` | 0 | spec.json 119,793B；55 组件 / 59 函数 / 1 action（与 README 59 @functions 对得上）。有 esm import.meta 警告，不影响产物 |
| 生成提示词 | `npm run prompt` | 0 | system-prompt.txt 38,576B / 38,122 字符，约 9.5k token（README 说约 8k，实测更大） |
| 测试 | `npm test`（vitest） | 0 | 5 文件 72 测试全过，11.89s；含 gallery 46 个手写程序逐个 parse 无错、spec 与 app library 一致性断言 |
| 构建 | `npm run build` | 0 | 97s，16 路由；`/`、`/gallery` 静态，`/api/chat` 等动态。无 key 也能构建（client 懒创建） |
| 启动 | `LLM_BASE_URL=http://127.0.0.1:4010/v1 LLM_API_KEY=mock LLM_MODEL=mock-model PORT=3100 npm run start` | — | Ready 205ms |
| 首页 | `curl http://127.0.0.1:3100/` | 200 | 44,616B，title「Open Intelligent UI」 |
| Gallery | `curl /gallery` | **404** | 生产环境 dev-only：`src/app/gallery/page.tsx` 明确 `NODE_ENV==="production"` 时 notFound。教学演示 gallery 必须用 `npm run dev` |
| 聊天中继 | `POST /api/chat`（带 Origin） | 200 | mock 的 Chat Completions SSE 被中继成 Responses 事件流：output_item.added → output_text.delta×6 → done → completed，OpenUI Lang 程序完整送达 |
| 同源检查 | `POST /api/chat`（无 Origin） | **403** | same-origin 检查生效，防止外部站点盗用服务端 key |
| Parser 验证 | `createParser(spec.schema, spec.root).parse(code)` | 0 | 合法程序（含 @Format 计算）errors/unresolved/orphaned 全空；坏程序报 `Unknown component "Nope"` 并列出全部可用组件，unresolved=['missing']——白名单在解析层强制，未知组件进不了渲染 |

## mock 端点收到的请求（8k 截断坑实测）

```json
{"model":"mock-model","stream":true,"messages":[{"role":"system","chars":38121},{"role":"user","chars":7}]}
```

- 服务端每次请求把完整系统提示词（38,121 字符 ≈ 9.5k token）发给模型——README「约 8000 token」偏保守，实测更大。Ollama 默认 4096 窗口必然静默截断，README 要求设 32768 是硬要求不是建议。
- 直连路径无纠错步得到验证：mock 返回什么就中继什么，服务端不校验 OpenUI Lang 合法性（校验在浏览器端 parser + 白名单）。Cloud 网关路径的纠错未测（需 key）。

## 卡点与发现

1. **依赖体积**：401 包 / node_modules 895MB，Next 16 + maplibre + katex 是大头；学员机预装要预留空间与时间（安装 68s、构建 97s）。
2. **gallery 只能 dev 模式看**，生产 404——与「活文档」定位矛盾，部署后学员看不到示例页。
3. **提示词成本实测**：每轮对话固定约 9.5k token 系统提示词，小上下文/本地小模型直接不可用；产品账要算这笔固定开销。
4. **安全设计实测成立**：同源 403、未知组件解析层拒绝、坏参数求 null（测试覆盖）、key 只在服务端。
5. esm 警告：generate 脚本有 import.meta 格式警告但产物正常，属上游 CLI 小瑕疵。

## 未验证

- 真实模型输出质量与 Cloud 纠错步（需 key，未调用付费服务）
- 浏览器端实际渲染画面（只验证到 SSE 中继 + parser；React 渲染由 72 个测试与 gallery 程序间接覆盖）
- SearchImage/Map 等需外部服务的组件
# RAGFlow 运行证据（2026-12-31）

## 结论先行
- **全栈部署在本机不可行**：无 Docker、无 Go 工具链；本机 4 核 / 8GB 内存（可用约 0.7GB），而默认部署是 7 个服务（ragflow-cpu + Elasticsearch + MySQL + MinIO + Kvrocks + NATS + ClickHouse），单个容器内存上限默认约 7.52 GiB。
- **最小可运行部分本次未实际运行**：仓库内容触发执行风险检查，按规则在用户针对这一风险明确点头前，不运行/构建/测试仓库代码。下文为纯文本查看完成的部署评估，未编造运行结果。

## 仓库状态
- 路径：`~/workspace/x-learning/C/ragflow`，126MB
- HEAD：`304f59d685d5dc98ec09d56b8fd7b4da876bf565`（2026-12-31 20:07 +0800，fix(file): remove MAX_FILE_NUM_PER_USER (#24620)）
- 形态：Go-only 单进程 `cmd/ragflow_server.go` 跑 Admin/API/Ingestor/Syncer/Chatter，DeepDoc 进程内 ONNX CPU 推理（`AGENTS.md`、`docker/README.md`）

## 本机环境实测
| 项 | 结果 |
|---|---|
| docker | 未安装（command not found） |
| go | 未安装 |
| CPU | 4 核 |
| 内存 | 总 7997MB，可用约 741MB |
| 磁盘 | 145G 可用 |

## 部署形态评估（纯文本查看 compose 与文档）
- 入口：`docker/docker-compose.yml`（ragflow-cpu，profile cpu）include `docker-compose-base.yml`
- 默认依赖（`docker/README.md` 明示）：Elasticsearch、MySQL、MinIO、Kvrocks、NATS、ClickHouse
- 可选替换：文档引擎 OpenSearch/Infinity/SereneDB/OceanBase/SeekDB/openGauss/Vastbase；元数据库 MySQL/PostgreSQL 等；可选 TEI 本地 embedding、Kibana、Jaeger、sandbox-executor-manager（privileged，挂 docker.sock）
- 资源账：`MEM_LIMIT` 默认 8073741824 字节 ≈7.52 GiB/容器（上限非预留）；ES 需宿主机 `vm.max_map_count>=262144`；MySQL innodb-buffer-pool 1G、redo 1G；镜像不含 embedding 模型，需外部模型或 TEI
- 安全注意：Admin 默认密码 `admin` 且 9381 默认发布到宿主机，部署前必须改并限源；connector 密钥未设时凭据明文存库

## 轻量运行路径评估（未执行，待确认）
按 `AGENTS.md` 测试分层，unit 层（`bash build.sh --test ./internal/parser/...`）不需要外部服务，但仍需：下载 Go 工具链、原生 CGO 静态库（pdfium/office_oxide/pdf_oxide/onnxruntime，经 `tools/scripts/download_dev_deps.py` 拉取）、DeepDoc 模型与 tokenizer 资产（`deps/download_deps.py`）。即「轻量」也是一次完整的原生依赖下载+CGO 构建，且 build.sh 选错 LLD 版本时二进制会在 main 前崩溃（AGENTS.md 明示需核对链接器）。
切分逻辑测试（`internal/parser/chunk`）与 DeepDoc 边界测试（crosspage_merge 等）是最适合教学的最小子集，但同样走 build.sh 路径。

## 教学建议
1. 课堂不要现场全栈部署：无 Docker/8GB 机器必翻车；用 compose 清单讲「单进程应用 + 一圈外部服务」的真实成本。
2. 演示解析质量走预置环境或云端，只看切分与引用溯源，记录表格错位/跨页断裂/OCR 错字三类失败。
3. 把 MEM_LIMIT、vm.max_map_count、Admin 默认密码、明文凭据四项做成部署检查清单练习。
4. 若要真跑最小子集：预先备好 Go 工具链与原生依赖缓存，课堂只跑 parser/chunk 单测子集并展示输出。

## 实跑补记（2026-12-31，用户明确同意后，隔离目录）
环境：复用 `~/workspace/x-learning/toolchain/` 官方 Go（go.mod 要求 go 1.27.4，工具链自动升级到 1.27.4）；GOPATH/GOCACHE/GOMODCACHE 全放 `~/workspace/x-learning/rag-run/`，`CGO_ENABLED=0`，不装系统级、不用 API key、不部署全栈。
首次运行因运行时重启中断（已下载约 488MB 模块缓存），重试后完成。

| 命令 | 退出码 | 结果 |
|---|---|---|
| `go test ./internal/parser/charset/` | 0 | ok（cached） |
| `go test -count=1 ./internal/parser/chunk/ ./internal/parser/tableutil/` | 0 | chunk ok 0.012s；tableutil ok 0.205s |
| `go test -count=1 -v ./internal/parser/charset/` | 0 | ok 0.026s（子测试含多语种 charset 解码） |
| `go test -count=1 ./internal/parser/splitter/` | 0 | ok 0.029s（nocgo 路径；首次因编译依赖超时 110s，重试通过） |
| `go test -count=1 -run 'TestCSV\|TestDocFlatten' ./internal/parser/parser/` | 0 | ok 0.037s |

四包共 138 个 Test 函数。依赖体积：模块缓存 1.6GB、构建缓存 671MB——「最小单测」也要先下 1.6GB Go 依赖，这是真实门槛。
未跑：DeepDoc/PDF 解析的 CGO 路径（pdfium/onnxruntime 原生库与模型未下载）、全栈部署（本机不可行，见上）。纯 Go 切分/字符集/表格工具层已实测通过。
教学建议更新：课堂可现场跑 chunk/charset 单测（预缓存模块后秒级），但必须预装依赖缓存；解析质量演示仍走预置环境。


---

# 第四部分：120 条精华原文

# X History / Bookmarks 精华整理

账号：jack（@JackCrackHell）
整理开始：2026-12-31

## 范围与进度

- X 的 Bookmarks 会跳转到 History 页面，同一页面含 Bookmarks / Likes 两个标签。本整理处理 Bookmarks 列表；Likes 未纳入。
- 已滚到底：最新约 23 小时前，最旧一条为 lidangggg @lidangzzz，2024-09-24。
- 总数 120 条（旧编号，已滚到末尾确认：最旧 lidang 2024-09-24；整理期间顶部新增 1 条，当前 121 条）。
- 已深挖：全部 120 条（旧编号；顶部新增 1 条后当前共 121 条，新增条未整理）。成人向/纯生活只登记。Likes 标签未纳入。
- 主题分布：以 AI Agent / Claude Code / Codex、RAG、上下文工程、编程工具与开源仓库为主，夹杂少量生活/成人向/币圈内容（后者只登记、不深挖）。

## 第一批（1–5）

### 1. noodle「通宵软件工厂」— 小码哥 @objboya

- 原帖：https://x.com/objboya/status/2138242193949176225
- 外部：https://github.com/poteto/noodle
- 精华：用 skills 编排多 agent，仓库含 dispatcher、loop、brain、worktree、monitor 等模块，思路是睡觉时让 agent 团队写代码、跑测试、合 PR。
- 存疑：原帖称个人月合 3,127 个 PR、团队 10,926 个，未独立验证；PR 数量不等于质量。
- 可借鉴：dispatcher 分发 + worktree 隔离 + monitor 巡检的无人值守流水线，但必须加人工审查与测试门禁。

### 2. 8 种 RAG 架构 — Ethan 恩宇 @UPing123zzz（12 月 29 日）

- 原帖：https://x.com/UPing123zzz/status/2137904150331724123
- 精华：Naive RAG（切分→Embedding→向量库→Top-K→注入→生成）只够 Demo，企业场景败于模糊查询、跨文档推理、知识过期、证据缺失。
- 8 种递进：Naive、Advanced（查询改写/重排）、Hybrid（向量+关键词/BM25）、Self-RAG（自评是否需检索/是否相关）、Corrective RAG（检索质量差时纠正/换源）、Graph RAG（知识图谱关系推理）、Multi-hop（多跳拆解）、Agentic RAG（agent 自主决定检索策略/工具）。
- 选型原则：先按失败模式选，不要一上来堆 Agentic；混合检索+重排是性价比最高的升级。做企业知识库时先把评测集按模糊/跨文档/过期分类，再决定加哪一层。

### 3. RAGFlow — Linwzot @Linwzot（12 月 29 日）

- 原帖：https://x.com/Linwzot/status/2137887672825945407
- 外部：https://github.com/infiniflow/ragflow
- 精华：开源 RAG 引擎，现定位 agent-native 数据库/上下文基础设施；强项是深度文档解析（版面、表格、扫描件）、可视化切分与引用溯源、混合检索与重排。
- 判断：解决企业 RAG 最痛的文档解析质量，而非只换向量库。部署较重，需评估资源与版本迭代；效果要用自有文档实测，不能只信推荐。

### 4. Context Engineering：Codex 与 Claude Code 的 Compaction — 我喜欢秋天 @FishWoWaterA（12 月 27 日长文）

- 原帖：https://x.com/FishWoWaterA/status/2137102686830899375
- 核心论点：允许模型遗忘，但必须赋予找回信息的能力；可恢复性决定压缩质量上限。普通摘要+可查原文通道，胜过精致但不可回溯的摘要。
- 六种做法：分层压缩、清理旧工具结果（observation masking）、遮蔽动作空间（action space masking，保工具定义护 prompt cache）、结构化摘要、可恢复压缩（删内容留指针：URL/路径）、状态外置。
- Codex 三路径：本地摘要（交接式 handoff prompt + 保留约 2 万 token 用户原文）、远端加密 compaction（保留约 6.4 万 token）、实验性换窗（不生成摘要，存笔记+history/notes 检索工具找回，默认关闭）。
- Claude Code 按成本分级：microcompact 清旧工具结果 → 复用 session memory 笔记 → 最后 full compact 九段式摘要；先 analysis 后摘要、禁工具调用、连败 3 次熔断。
- 工程顺序：先持久化完整历史（只追加、稳定 ID）→ 保持前缀稳定护缓存 → 清旧工具结果 → 结构化摘要（保留用户原文、标注省略位置）→ 历史查询工具（先字面搜索+按 ID 读）→ 预算提醒/后台笔记。
- 评估指标：别只看压缩率，要测约束保留率、决策召回率、重复失败率、恢复成本、缓存命中率。
- 来源说明：Codex 部分对照开源代码，Claude Code 部分来自官方文档与社区源码解读；文中常量宜作量级参考。

### 5. session-master-kit — Tiager @TiagerBao（12 月 27 日）

- 原帖：https://x.com/TiagerBao/status/2137432218543161566
- 外部：https://github.com/lsliwko/session-master-kit
- 精华：零依赖多 agent 编码编排（Claude Code/Codex/Cursor/Copilot/Ollama 等，Python 3.12+，MIT，star 很少属早期项目）。机制：一个 master session 锁、任务/问题台账（T<n>/Q<n>，JSONL 只追加）、给子 agent 写 brief、隔离工作副本并行后顺序合并、本地 SQLite 代码/文档搜索索引、token/成本遥测与本地 dashboard、handover 文件跨重启。
- 存疑：README 自报子 agent 输入 token -33.3%、找规则 -95.8%、找代码 -61.1%，为单项目自测，需复现。
- 可借鉴：与第 1、4 条互补，是「状态外置+台账+交接」的现成实现，可借鉴 brief/ledger/handover 设计，不必全盘引入。

## 第一批主题归纳

五条是一条线：多 agent 编排（noodle、session-master-kit）+ 上下文管理（Compaction 长文）+ RAG 升级路径（8 种架构、RAGFlow）。

优先顺序建议：先状态外置与历史可查（4、5），再检索质量（2、3），最后无人值守流水线（1）。

## 第二批（6–20）

### 6. 单元测试已死？— meng shao @shao__meng（12 月 25 日）
- 原帖：https://x.com/shao__meng/status/2136343510055793020
- 精华：转述 Kaspresso 作者文章。论点不是不要测试，而是 AI 生成代码时代细粒度单测/TDD 边际价值下降，投入应移到 E2E、契约测试与安全发布（灰度、回滚、监控）。绑定实现细节的单测维护成本高、易给虚假信心；行为/契约层测试更耐重构。
- 用法：让 agent 写代码时要求同时补 E2E/契约测试并跑通，而不是刷单测覆盖率；发布侧做 feature flag + 自动回滚。核心算法/财务等高风险逻辑仍需单测。属作者观点；引用长文未逐段读完。

### 7. DuckDB 布道者 Steven Lee — 灰狐 @huihoo（12 月 25 日）
- 原帖：https://x.com/huihoo/status/2136295291917881718
- 精华：Steven Lee 2019 年关注 DuckDB，2020 年写 duckdb_fdw 打通 PostgreSQL 与 DuckDB（DuckDB 作 PG 插件），累计 40+ 个 DuckDB 插件（本人自述）。
- 知识点：duckdb_fdw 可在 Postgres 里用 SQL 查 DuckDB 的列式分析能力，OLTP 与 OLAP 不必二选一；PG 存状态 + DuckDB 本地分析有现成桥接件。

### 8. 系统设计面试笔记 — 大财哥 @daca9527（12 月 24 日）
- 原帖：https://x.com/daca9527/status/2136051256955207896
- 外部：https://github.com/liquidslr/system-design-notes
- 精华：《System Design Interview》笔记仓库，按章节整理负载均衡、缓存、一致性哈希、限流、短链、爬虫、通知、Feed、聊天、搜索补全、YouTube、Google Drive 等，配图多、适合速览。
- 答题骨架：需求澄清→容量估算→API→数据模型→高层架构→瓶颈深挖（缓存/分片/队列）。二手笔记深度有限；同类付费站约 $199/年量级、营销多，先用免费笔记。限流/队列/缓存/Feed 设计可迁移到 Agent 任务系统。

### 9. garak：LLM 漏洞扫描器 — 薛猫 @EeAkkzdtv（12 月 25 日）
- 原帖：https://x.com/EeAkkzdtv/status/2136277120934625549
- 外部：https://github.com/NVIDIA/garak
- 精华：NVIDIA 开源（Apache-2.0，Python，pip 安装），命令行对目标模型跑 probes + detectors，覆盖提示注入、越狱、数据泄露、幻觉/虚假信息、有害内容，输出报告；支持多种模型后端与 REST 目标。原帖称 1.29 万 Star、190+ 探针，量级可信、数字随版本变。
- 用法：上线前纳入 CI 做红队回归，尤其客服/知识库类 Agent。扫描产生大量请求与成本；通过扫描 ≠ 安全，仍需权限隔离与输出过滤。

### 10. DuckLocal — 灰狐 @huihoo（12 月 24 日）
- 原帖：https://x.com/huihoo/status/2136121729877700869
- 外部：https://ducklocal.app ；https://github.com/JetSquirrel/DuckLocal
- 精华：基于 DuckDB 的本地优先数据工作空间：仪表盘图表可拖动缩放、每个任务独立工作区（标签页/数据/历史）、边写 SQL 边预览、查询计划与结果并排。
- 参考价值：「人+agent 共用本地数据沙盒」的产品形态，agent 查数、人看图表在同一工作区。演示视频未逐帧读。

### 11. Postgres 扩展全家桶 — Devansh Goel @0xgoel（12 月 25 日）
- 原帖：https://x.com/0xgoel/status/2136141177917481037
- 清单即知识点：pgvector 向量检索、PostGIS 地理、TimescaleDB 时序、JSONB 文档、tsvector 全文搜索、pg_cron 定时、pgmq 队列、LISTEN/NOTIFY 实时事件、RLS 多租户隔离、pg_partman 分区、Citus 分片、PgBouncer 连接池、pg_stat_statements 慢查询、pgAudit 审计、Debezium CDC、Patroni 高可用、pgBackRest PITR 备份、PostgREST 无后端 REST API。
- 观点：加 Redis/Kafka/ES 之前先看 Postgres 能否胜任。中小规模极划算，超大规模/极端延迟仍需专用系统。一个 PG 同时做业务库+向量库+队列+定时，是 Agent 后端最省运维的起点。

### 12. 免费书《DuckDB in Action》— 灰狐 @huihoo（8 月 2 日）
- 原帖：https://x.com/huihoo/status/1951716927137149077
- 精华：315 页 PDF（MotherDuck 提供，下载页未深读）。DuckDB 是嵌入式列式分析库，可直接查 JSON/CSV/Parquet/SQLite/Postgres 数据，与 Python/R 集成；已能整合 SQLite/PostgreSQL/MariaDB 等扩展。系统学 DuckDB 的免费材料，与 7/10/13/14 构成 DuckDB 专题。

### 13. AI 时代数据存储参考架构 — 灰狐 @huihoo（12 月 24 日）
- 原帖：https://x.com/huihoo/status/2136122060574580767
- 精华：PostgreSQL（状态与记忆）+ DuckDB（本地算力沙盒）+ MotherDuck（云端弹性扩展）。传统数仓为人类固定报表设计，Agent 需要可编程、即时、本地可跑的分析；状态/记忆放 PG 保证一致性，探索性计算下放 DuckDB 避免压垮主库，超本地时上 MotherDuck。
- 判断：本批最可直接落地的架构图，与第 11 条互补（PG 管状态，DuckDB 管算力）。MotherDuck 为商业云，需评估成本与数据出境。

### 14. DuckLocal 作者自荐 — JetSquirrel @JetSquirrel2048（12 月 24 日）
- 原帖：https://x.com/JetSquirrel2048/status/2136122114049130756
- 外部：https://github.com/JetSquirrel/DuckLocal
- 精华：定位「专门给 agent 和人做交互的本地数据工作空间」，local-first、原生基于 DuckDB。与第 10 条同一产品；价值在作者视角：人机共用同一数据工作区，而非 agent 黑箱查数。早期项目，成熟度需自测。

### 15. CVEDeck 本地漏洞情报库 — 王富贵 @wfg8888（12 月 23 日）
- 原帖：https://x.com/wfg8888/status/2135749912046711042
- 外部：https://github.com/HACKER2025998/cvedeck
- 精华：桌面应用，聚合 NVD、CISA KEV、EPSS、Exploit-DB、Metasploit、nuclei、MITRE ATT&CK、Vulhub 等，支持离线库与 Claude 助手。
- 知识点：漏洞优先级别只看 CVSS，要叠加 KEV（已被利用）+ EPSS（被利用概率）排序。做安全类 Agent 时是现成的多源情报聚合层；注意 Exploit 数据合规边界，个人项目需审计代码再用。

### 16. Codex AGENTS.md 配置 — Frad @FradSer（12 月 23 日）
- 原帖：https://x.com/FradSer/status/2135586127719801215
- 外部：https://github.com/FradSer/dotfiles （原 AGENTS.md raw 链接已 404，仓库已演进；chezmoi 管理的 dotfiles）
- 精华：把个人编码规范写成 AGENTS.md 让 Codex/Claude Code 每次自动遵循，低成本提升 agent 输出一致性。链接失效的教训：此类配置迭代快，收藏应存内容而非只存链接。跳过权限确认类别名慎用。

### 17. 用 Claude 变现长文（已补读）— Josime @Josime（12 月 23 日）
- 原帖：https://x.com/Josime/status/2135435209914884409
- 长文：Deniz Sancar《How to Make Actual F*CK YOU Money With Claude in 2027》https://x.com/densancar/status/2135043503075835908
- 精华：①卖结果不卖工具，找已有预算的痛点（获客、客服、内容生产、内部流程），先人工交付验证再产品化；②用 Claude 做全栈杠杆：调研、落地页与外联文案、MVP、自动化交付与复盘，一人顶小团队；③获客靠内容与冷启动外联的量变，产品靠快速迭代与定价实验；④收入结构从服务费→产品化订阅→资产化。
- 批判：标题与收益叙事营销性强，幸存者偏差明显，无可验证收入数据。可取「先卖后建、人工验证、再自动化」的顺序，不可取暴富预期。

### 18. OpenAI Intelligent UI — xiaohu @xiaohu（12 月 23 日）
- 原帖：https://x.com/xiaohu/status/2135407847743189245
- 外部：https://xiaohu.ai/article/openai-intelligent-ui/
- 精华：不让模型直接写 HTML，而是输出 Markdown + JSX 组件，由前端受控渲染。模型负责内容与组件选择，渲染层负责样式/安全/一致性，避免任意 HTML 的 XSS、样式失控与不可预测布局。
- 可抄架构：模型输出结构化组件描述 + 白名单组件库渲染。二手解读，细节以 OpenAI 官方为准。

### 19. RSI 式 Agent 工作流 — Cynthia @Cynthia（12 月 22 日附近）
- 原帖：https://x.com/Cynthia/status/2135259512825905247
- 精华（已读部分）：把 agent 工作做成闭环——执行→自评/反思→沉淀经验→下一轮改进提示/工具/流程，让系统从失败中更新工作方法，而非只完成单次任务。
- 最小落地：任务后自动写复盘到记忆库，定期把高频失败转成检查清单/skill。RSI 一词有营销放大，实际多为反思+记忆工程。
- 补读后半：闭环为执行→记录失败与决策→提炼成规则/skill/检查清单→下一轮 agent 自动加载→用评测验证是否真的变好。关键是经验外置成文件而非留在对话里，并设人工审核门防止错误经验自我强化。实质是反思+记忆+评测工程。

### 20. Elad Gil《AI 10X acceleration in 2027》（已补读）— 曾颖 @zengying（12 月 22 日附近）
- 原帖：https://x.com/zengying/status/2135119479915135036
- 长文：https://x.com/eladgil/status/2133665154470683001
- 精华：①AI 加速进入组织层：不只是个人提效，而是公司围绕 AI 重组流程/团队（举 Long Lake、Brain Co、Cognition 等例；社区注释指出未披露利益关联，阅读打折）；②模型与 harness 共同进化，长时间自主运行的 agent 改变软件生产与公司形态；③机会在把 AI 嵌入真实工作流与数据闭环，而非套壳聊天；④不确定性极高，作者自称许多猜测可能错误。
- 对照：2027 规划应押注 agent 工作流重构与数据/分发资产，而非单点工具。

## 第二批主题归纳

三条线：①数据层——DuckDB 专题（7/10/12/13/14）+ Postgres 全家桶（11），合起来是 Agent 后端数据架构；②工程质量与安全——单测已死（6）、garak 红队（9）、CVEDeck 情报（15）；③Agent 工作方式——AGENTS.md 规范（16）、Intelligent UI（18）、RSI 闭环（19）。系统设计笔记（8）是面试/架构速查。

## 第三批（21–32）

### 21. GitCharm 插件 — Yufan Sheng @syhily（12 月 18 日）
- 原帖：https://x.com/syhily/status/2133741801299423698
- 精华：VSCode 装 GitCharm 获得 JetBrains 式 Git 页面（Git Log/分支图/冲突解决），不必换 IDE。多 worktree 并行时清晰分支图有助于人审 agent 提交。仓库地址未核实（猜测地址 404），以 VSCode 市场为准。

### 22. Elad Gil 长文中文版 — 哈呀 HaYa @Gong987123（12 月 18 日）
- 原帖：https://x.com/Gong987123/status/2133898807247290586
- 精华：与第 20 条同一篇的中文译版入口，观点见第 20 条。马斯克点赞是传播话术，不构成背书。

### 23. 开源多 Agent 四件套 — 苏茶 @Suercha007（12 月 18 日）
- 原帖：https://x.com/Suercha007/status/2133942761422512286
- 精华：Orca 一个窗口统管 Codex/Antigravity/Claude Code 与多个 Git worktree；Magpie 多 Codex 账号额度池、撞限额自动切换；Ego Lite 让 AI 在独立后台浏览器查资料（带登录态、不打断人）；Cua Driver 虚拟光标后台操作本地软件、不抢物理鼠标。
- 组合逻辑：编排层+额度层+浏览器层+桌面操作层，补齐多 agent 落地四块短板。多账号额度池可能违反服务条款，商用慎用；成熟度需自测。

### 24. Claude Code 最佳实践重构（官方）— ClaudeDevs @ClaudeDevs（12 月 18 日）★本批最重要
- 原帖：https://x.com/ClaudeDevs/status/2133677663692947473
- 外部：https://claude.dev/blog/rethinking-claude-code-best-practices/
- ①最佳实践从 prompt 转向 setup：人退出回路的地方，必须由模型/harness/环境接管。
- ②删 CLAUDE.md 冗余：目录结构、think hard、全大写 IMPORTANT、逐步指令、旧模型补丁、工具能查的格式都删；只留代码里看不到的约束并写明原因；用 /doctor prompt-audit 审计。
- ③权限：auto mode 分类器审批，清理旧 allow 规则（如 Bash(git push *) 会放行 force push），autoMode 设置里写 environment/allow/soft_deny/hard_deny。
- ④不可逆操作设 deny：Read(/.env)、Read(~/.ssh/**)、Bash(git * --hard*)、npm publish 等，判断标准是「错一次能否撤回」。
- ⑤沙盒限制命令能读写的路径与域名，防依赖脚本偷 .env；长任务放云端 session，密钥用 network secrets（agent 用得到但看不到）。
- ⑥检查先行：先写验收测试（E2E/property/differential 优于纯单测），测试目录设 deny 编辑防 agent 改测试凑过；verify skill 让 agent 真跑应用。
- ⑦Stop hook 跑 scripts/check.sh，退出码 2 打回重做（测试失败常退出 1 会被当 hook 坏掉，要转换），连败 3 次放行防死循环。
- ⑧CI 跑同一套 check.sh，CODEOWNERS 保护 .github/.claude/测试等决定通过与否的文件，默认分支保护+必需评审。
- ⑨PR 先由新 session 的 Claude 评审，REVIEW.md 写清「失败意味着什么」与不报 nit；按风险分级人工评审 0/1/2 人。
- ⑩编排：主 session/coordinator 拆任务开 thread；云端 thread 不读仓库 deny/hook，CI 与评审必须兜底；给大任务而非小步喂饭。

### 25. systemdesign.academy 推荐 — 泰瑞 @Xuyus28（12 月 17 日）
- 原帖：https://x.com/Xuyus28/status/2133460087473885446
- 精华：同第 8 条，付费系统设计课程+lab，先用免费笔记再决定付费。

### 26. 6 步用 Orca 搭多 agent 团队 — 数字生命 king @shjinjn14110（12 月 17 日，已补全文）
- 原帖：https://x.com/shjinjn14110/status/2133566068820254770
- 6 步：①先定目标与验收标准，大任务拆成可独立交付的小任务；②建团队角色，指挥/执行/审核分离，主 Agent 只派单不下场；③每角色配模型与工具权限，简单活用便宜模型、难活用强模型；④任务进队列并行跑，状态与产物落文件而非只留在对话里；⑤审核用插件/独立 Agent 查代码质量、测试与引用真实性，不过关打回；⑥决策、踩坑、模板沉淀进 LLM Wiki 可检索条目，下次先检索复用。
- L0–L3 分级：L0 简单问答单 Agent 直答；L1 单步执行；L2 多步需规划与验证；L3 长程高风险需多 Agent+人工审核。级别越高审核越严、模型越强。
- 存疑：提速/省 token 为作者自述、无对照；多 Agent 增加总 token，省的是墙钟时间与返工。先从 L2 试点，别全 L3。

### 27. 120 个架构与 AI 编程术语 — Stanley @Stanleysobest（12 月 16 日）
- 原帖：https://x.com/Stanleysobest/status/2133105070866645287
- 精华：你说不清楚的架构 AI 也写不出来，懂术语比换模型有用。给 agent 下指令时用准确术语（幂等、背压、最终一致性、熔断、限流等）能显著减少返工。120 条未逐条读完，适合当速查表存档。

### 28. 逆向 Codex 桌面端 Skydive Computer Use — Ce Gao @gaocegege（12 月 16 日，已补博客全文）
- 原帖：https://x.com/gaocegege/status/2133105251935007214
- 博客：https://gaocegege.com/Blog/genai/codex-skydive
- 三进程：宿主 ChatGPT.app（Electron，分发/配置/验签，Unix socket+一次性 token 收发 NDJSON）；SkydiveHelper（255KB 热键守护，App Sandbox，Carbon 全局热键，XPC 校验签名）；Skydive.app（约 18.2MB 原生 Swift/Metal 核心引擎，未开 Sandbox 以申请屏幕录制/辅助功能权限）。鉴权复用 codex app-server 子进程 stdio JSON-RPC。
- 实时链路：内嵌 LiveKit WebRTC，`realtime/sd` 一次 JSON POST 合并会话初始化与 SDP 协商；Opus+H.264 固定协商、DTLS 1.3 并入 ICE、SCTP 0 号通道带外预协商省握手、预热票据存本地 SQLite 跳过信令等待、过期自动回退。DataChannel 单消息上限 64KiB，大状态分片顺序传输；流式增量指令 begin/delta/ready，高危动作 safety 事件；每帧 SEI 写采集时间戳，端到端耗时拆 12 阶段回传。
- 多屏与 AX 树：鼠标所在屏高清大图、其余屏缩略图条同帧，点击缩略图切主屏，帧代际栅栏拦截过期坐标动作；AX 树 9 项精简后只喂增量 diff，与浏览器端共用同一 Swift ComputerUseCore（编译 Wasm）。
- 共享控制：双光标分离；物理输入抢占时释放修饰键、发 NACK 让模型丢弃队列指令重新规划；密码框保护、焦点防窃取、高危动作审批卡与点击倒计时复核。
- 本地存储：SQLite 为主存（乐观锁 state+pending 队列），VFS 笔记/记忆密文存 files 表，历史截图音频分片按需回传。
- 限制：逆向推断非官方文档，与 macOS 26 及私有接口绑定深，跨平台复用空间小，系统大版本适配成本高。

### 29. Addy Osmani 用 Claude Code 建应用 — Miles Ma @miles_mazy（12 月 15 日，已补全文）
- 原帖：https://x.com/miles_mazy/status/2132746729594212854
- 长文：https://x.com/addyosmani/status/2132737146096353512
- 工作流：①先出计划/规格，人确认再写代码；②任务拆小，一次一个可验证增量；③自验证 loop：自动跑测试/构建/lint/截图对比，失败读报错自修，循环到绿；④子 Agent 互审：一个写、一个以 fresh context 审，或并行探索方案择优，避免同上下文自我确认偏差；⑤bug 先写复现测试再修，UI 问题用截图/录屏证据。
- 纠偏：Miles 称 Addy 为 Claude Code 核心开发者不实，Addy 是 Google Chrome 团队工程师。与官方最佳实践同在 CLAUDE.md、计划模式、测试驱动、check.sh；异在 Addy 强调个人 loop 纪律与子 Agent 互审，官方强调权限/沙箱/团队配置。

### 30. 5 个开源安全工具 — govin.eth @goan999999（12 月 14 日）
- 原帖：https://x.com/goan999999/status/2132424199679656384
- 清单：mitmproxy（流量抓包/接口安全）、Trivy（容器/依赖/IaC 漏洞扫描）、Gitleaks（密钥泄露检测）、Promptfoo（LLM 红队与评测）、ZAP（Web 应用安全扫描）。Star 数为发帖时数据（47k/38k/29k/25k/16k 量级）。
- 组合成 AI 自动化安全审计流水线：抓包→扫依赖→查密钥→测 LLM→扫 Web。仅限授权测试。与 garak（9）、CVEDeck（15）构成安全专题。视频未逐帧读，文字已覆盖。

### 31. /eval-builder 代码审查评测 — ClaudeDevs @ClaudeDevs（12 月 15 日）
- 原帖：https://x.com/ClaudeDevs/status/2132635379463537078
- 精华：把历史 PR/评审意见转成可重复运行的 eval，衡量 code review agent 是否真的抓到问题，而非凭感觉调 prompt。任何 agent 上线前都应有回归评测集，与 check.sh/CI（24）、经验闭环（19）配套。视频未逐帧读。

### 32. Noah 金钱长文（已补全文）— 徐笑笑 @xuxiaoxiao666（12 月 12 日）
- 原帖：https://x.com/xuxiaoxiao666/status/2131433328154726455
- 长文：Noah @antibearthesis https://x.com/antibearthesis/status/2130369758831034744
- 核心概念：自由月数=可快速变现资产÷月支出；Enough=年支出×想要的自由年数，写成一句话。避零：不用杠杆/期权、不背高息债、5 年内要用的钱不进股市、单股 ≤约 10%、跌 50% 需涨 100% 回本。Bessembinder 研究称仅约 4% 股票创造全部净财富，支持低成本指数核心。价格法则算例：50 倍 PE 买入需十年约 20.6% 年盈利增长才得 10% 回报。
- 三种投资者：Index Builder 全指数、Core-and-Conviction 指数核心+有限信念仓、Business Analyst 深研个股，6 题自测区分。
- Wealth Day 年度复盘（约 6 小时，Block 0–8）：收集账目→资产负债/跑道→Enough→Zero Audit→差距审计与自测→组合蓝图→每股一张决策卡（故事/世界/生意/价格/赔率/改主意条款/仓位，无卡不买）→Crash Letter（跌 30% 打开，写明等待天数与卖出理由）→一页纸 Operating Manual（储蓄率、跑道目标、自动定投、仓位上限、下次复盘日）。
- 存疑：作者自称收入与浏览量属个人品牌引流；示例人物虚构，美式税务语境需本地化，非投资建议。数字多引一手源并附 Sources，可信度高于一般理财帖。

## 第三批主题归纳

主线是多 Agent 工程化：Orca 组合（23/26）+ 官方 setup 最佳实践（24）+ eval 评测（31）+ RSI 闭环（19 补），可拼成一套可落地的 agent 开发规范。安全线补齐 mitmproxy/Trivy/Gitleaks/Promptfoo/ZAP（30）。变现/财务/产业观点（17/20/22/32）为认知类，营销成分已标注。

## 第四批（33–47）

### 33. Mac 多开 Agent 发热真凶是 Spotlight — 溫瑜 @awefar_ai（12 月 11 日）
- 原帖：https://x.com/awefar_ai/status/2131257983556637037
- 精华：多 worktree + node_modules/.next/dist 等高频生成文件被 mds_stores/mdworker 反复索引，作者称 CPU 60–120%→约 10%、温度降 8–12°C（个人实测，存疑需自测）。
- 方法：系统设置→Spotlight→隐私→添加代码根目录，或目录内放空文件 `.noindex`；排查先看活动监视器 mds_stores/mdworker。先确认进程再关索引。

### 34. gstack：工程流程封装成 Skills — 旺旺 @TiagerBao（12 月 9 日）
- 原帖：https://x.com/TiagerBao/status/2130610497708077167
- 外部：https://github.com/garrytan/gstack
- 精华：Garry Tan 开源，把软件工程流程封装成 Agent Skills。帖称 62 skills、bug 检出 42.2%→78.9% 等（营销数字，无评测方法，存疑）。
- README 现版：定位可信交付（review/QA/危险命令 guard/带证据 PR），11 个 skills 约 797 tokens，命令如 /office-hours、/review、/gstack-ship；guard 回放 254,322 次真实调用、拦截 931/948 次危险命令（约 98%）、误拦 2.1%；review 在 19 个真实 PR 上发现 35 个问题 vs 无 review 25 个。README 已迭代，与帖中版本不一致。价值在 guard+证据化 PR 流程，而非照搬全套。

### 35. 验证分层观点 — Frad @FradSer（12 月 4 日）
- 原帖：https://x.com/FradSer/status/2128770022491463916
- 精华：一句观点——Lean 证架构、TLA+ 查业务逻辑、E2E 查 UI/UX。Lean 是开源编程语言+证明助手，可形式化验证代码。价值是验证分层思路：不变量/协议用形式化方法、界面用 E2E；成本高，只适合核心模块。纯观点，无数据。

### 36. 野心是 Agent 的瓶颈 — Royce Chen @rchen1386（12 月 3 日）
- 原帖：https://x.com/rchen1386/status/2128390002681995566
- 原文：Addy Osmani https://x.com/addyosmani/status/2128026328871952420
- 精华：四招——工期除以 30、删掉所有人、扔掉流程、质疑前提。具体方法：backlog 扩到 50 条、每周 20 个实验只留 3 个、给项目设 kill date、维护 IMPOSSIBLE.md 记录被否方案及原因、用 revert rate 而非产出量衡量质量。核心是把约束当假设逐个放松。
- 标注：「100 倍价值」为营销夸大；经验观点非实证。原文图片表格未读到文本。适合做任务拆解与实验漏斗的提示框架。

### 37. 动态 Workflow：为每个任务现写 Harness — 澜知AI @LanzhiAI（12 月 3 日）★
- 原帖：https://x.com/LanzhiAI/status/2128333150220845119
- 原文：Thariq https://x.com/trq212/status/2061907337154367865
- 精华：动态 workflow 让 Claude 为任务现写 harness 脚本并行派发子 Agent，模式包括 classify-and-act、fan-out-and-synthesize、adversarial verification、generate-and-filter、tournament、loop-until-done；触发词 ultracode。适合迁移/审计/深度研究等大任务，代价是 token 消耗显著上升，需设预算与验证环节。本批最可直接借鉴的编排模式清单。转发帖本身只有营销话术。

### 38. 同 36 营销转发 — Miles Ma @miles_mazy（12 月 2 日）
- 原帖：https://x.com/miles_mazy/status/2128105651578495316
- 同引 Addy ambition 文，无新增信息，精华见 36。

### 39. tailcat：无账号加密直连 — 明子206 @mingzi206（12 月 1 日）
- 原帖：https://x.com/mingzi206/status/2127675723561554223
- 外部：https://github.com/tailscale/tailcat
- 精华：Tailscale 开源，像 netcat 但走 Tailscale 数据面、无控制面；一端 `tailcat listen` 生成连接串、另一端 `tailcat connect <串>`，可转发 TCP/UDP、做 SOCKS5 或文件传输。连接串即凭证，泄露等于放行，须当密钥保管。Agent 远程调试/跨机传文件有用，生产环境慎用无身份体系的直连。

### 40. DeepEval 评测框架 — 苏茶 @Suercha007（12 月 1 日）
- 原帖：https://x.com/Suercha007/status/2127589192414953613
- 外部：https://github.com/confident-ai/deepeval
- 精华：pytest 风格写评测、LLM-as-judge、支持 CI 集成；指标覆盖自定义/Agent/语音/多轮/RAG/MCP/多模态，如 AnswerRelevancy、Faithfulness、ToolCorrectness、TaskCompletion。「最全/19.7k Star」为帖中说法。价值在指标目录可当 Agent 评测 checklist，落地需自建 golden set 校准 judge；Confident AI 平台为商业引流。

### 41. Hindsight 共享长期记忆 — meow @meow2149（12 月 1 日）
- 原帖：https://x.com/meow2149/status/2127582485129179353 （详情页显示不存在，已在列表展开读全文；视频未播放）
- 外部：https://github.com/hindsightai/hindsight
- 精华：让 Claude Code/Codex/Cursor/OpenCode/Pi 共享长期记忆，retain/recall/reflect 三操作、跨 harness 共享、支持本地部署与 MCP。帖称 64.3k Stars、LongMemEval 91.4%，厂商口径存疑。价值在统一记忆层接口设计；引入前验证记忆污染与隐私边界。

### 42. open-intelligent-ui — Rabi Shanker Guha @rabi_guha（12 月 1 日）
- 原帖：https://x.com/rabi_guha/status/2127519678976115065 （详情页显示不存在，列表内容完整）
- 外部：https://github.com/thesysdev/open-intelligent-ui
- 精华：基于 OpenUI 的生成式 UI，模型流式输出 OpenUI Lang 渲染地图/图表/表单/小工具，59 个 @functions、Node 24、支持 OpenAI 兼容 API 与 Ollama 本地模型、含 16 例 benchmark。与第 18 条 Intelligent UI 同线。依赖 Thesys 网关有供应商锁定，可用直连 API 绕开。

### 43. Claude Code 团队怎么做 Code Review — Stanley @Stanleysobest（12 月 1 日）
- 原帖：https://x.com/Stanleysobest/status/2127498192623931886
- 原文：Addy Osmani https://x.com/addyosmani/status/2114604912520921136
- 精华：Claude 写约 90% 代码、PR 量翻倍而 revert 率降 40%（团队自报）；六层审查（本地自检/CI/自动 review bot/人工/合并后监控等）、自动评论约 59% 为噪声需调阈值与去重、人类只看高风险 diff。价值在分层审查与噪声治理。

### 44. Uber 每月评测 100 万次 Agent Skill 调用 — govin.eth @goan999999（11 月 30 日）★本批最有工程价值
- 原帖：https://x.com/goan999999/status/2127251139772555675
- 原文：https://x.com/UberEng/status/2125008806249930999
- 精华：skills 市场 1 年从 1→5,000+、月调用 100 万+；三级分层 Domain/Core/Always-on（约 100 个常开）；aifx 统一分发到 Claude Code/Codex/OpenCode；评测配比约 5% golden / 80% 真实 prompt 轨迹评分 / 15% 作者判定，70–90% 通过率比 100% 更有信息量；消融实验显示带 skill 时工具错误少 6 倍、快 31%、盲评胜率 87%（单技能案例）；Code Mode 避免 100+ MCP 工具定义占 50–70k tokens；log-papercut 让 Agent 自报摩擦，3 个月数千条。
- 借鉴：企业级 skills 治理 = 分层 + 轨迹评测 + 消融实验。

### 45. 同 43 营销转发 — Miles Ma @miles_mazy（11 月 30 日）
- 原帖：https://x.com/miles_mazy/status/2127160085864091826 ，无新增，精华见 43。

### 46. piwork 团队 AI 工作区 — robotbird @robotbird01（11 月 30 日）
- 原帖：https://x.com/robotbird01/status/2127119678982815921 （详情页不存在，父帖未读到，不编造）
- 外部：https://github.com/robotbird/piwork
- 精华：基于 Pi Agent 的团队 AI 工作区，共享会话/文件/技能、支持多模型与自托管，偏早期项目。价值在团队级 Agent 工作区形态参考，成熟度存疑。

### 47. 同 44 营销转发 — Miles Ma @miles_mazy（11 月 30 日）
- 原帖：https://x.com/miles_mazy/status/2127028790163595747 ，无新增，精华见 44。

## 第四批主题归纳

编排与治理是主线：动态 workflow 六模式（37）、Uber skills 分层+轨迹评测+消融（44）、gstack guard+证据化 PR（34）、分层 code review 与噪声治理（43）。评测工具补 DeepEval 指标目录（40）；记忆层 Hindsight（41）；生成式 UI 再添 open-intelligent-ui（42）。注意 Miles 的三条多为同文营销转发，已去重指向原文。

## 第五批（48–62）

### 48. Agent 干活时的批判性思维 — Royce Chen @rchen1386（11 月 29 日）
- 原帖：https://x.com/rchen1386/status/2126758232404394059
- 原文：Addy Osmani https://x.com/addyosmani/status/2117512471930167377
- 精华：防「认知投降」四法——先自己写判断再看 Agent 输出、要求 Agent 给出反方论证与不确定性、保留人工手写核心模块的练习、定期无 AI 复盘系统。观点文无实证；价值是把审查动作制度化，而非只看测试全绿。

### 49. 同 48 转发 — Miles Ma @miles_mazy（11 月 28 日）
- 原帖：https://x.com/miles_mazy/status/2126500988812345754 ，无新增。

### 50. gflow-cli 调用 Google Flow — Draco @Dracoshowumore（11 月 26 日）
- 原帖：https://x.com/Dracoshowumore/status/2125957887713329272 （详情页不存在，列表全文已读）
- 外部：https://github.com/ffroliva/gflow-cli
- 精华：MIT、PyPI 安装，用 CLI/MCP 调用 Google Flow：Veo 3.1/Omni 文生/图生视频、Nano Banana 生图，可接入 Claude Code/Cursor/Codex。关键安全设计是 `--no-spend` 防 Agent 误花额度、生成前费用确认。免费额度随 Google 政策变化，存疑；非官方项目注意账号风控。

### 51. RSI 概念演示幻灯片 — Jackywine @Jackywine（11 月 26 日）
- 原帖：https://x.com/Jackywine/status/2125798329917714835
- 外部：https://claude.ai/artifact/Cy2d8Vn63CnzCtonA1LSah （canvas 动画，文本层不可读，未完整读完）
- 精华：以自改幻灯片演示递归自我改进概念。属概念演示/观点，无实证，勿当 RSI 证据。

### 52. Harness 省钱：成本护栏 — Ling @savvy_luvvvv（11 月 25 日）
- 原帖：https://x.com/savvy_luvvvv/status/2125447600644710796
- 原文：Iron Giant https://x.com/irongiantXBT/status/2122662343306059780
- 精华：给 Agent 加预算上限、工具调用白名单、上下文裁剪、失败熔断与成本日志。作者自报成本大幅下降，个人数据存疑。最可借鉴：把成本护栏做进 harness，而非靠提示词自觉。

### 53. AI Native 公司与 RL 环境 — 郭宇 @turingou（11 月 25 日）
- 原帖：https://x.com/turingou/status/2125378340103565646
- 精华：引用「到 2030 年每家公司都会成为 RL environment 公司」的预测。观点无数据；启发是把业务流程做成可评测、可回放的训练环境。

### 54. 成人向（只登记）— kiko @kiko_0w0（11 月 25 日）
- 原帖：https://x.com/kiko_0w0/status/2125298312624705811 ，按规则不深挖。

### 55. MCP 两项新能力 — ClaudeDevs @ClaudeDevs（11 月 25 日）
- 原帖：https://x.com/ClaudeDevs/status/2125287609919238456 （视频未播放，读帧与文案）
- 精华：官方发布——sampling 让 MCP server 反向请求模型补全；interactive apps 让工具返回可交互 UI。对工具设计意味着 server 可主动要推理、结果可带界面，需注意权限与成本归属。

### 56. Claude Plugins 打包分发 — Claude @claudeai（11 月 24 日）
- 原帖：https://x.com/claudeai/status/2124903727460901155
- 精华：官方发布 plugins，把 connectors 与 skills 打包分发。价值在插件化分发与权限声明；产品发布，效果需自测。

### 57. 同 58 转发 — momoai @momoai233（11 月 23 日）
- 原帖：https://x.com/momoai233/status/2124691407566045524 ，无新增。

### 58. 三模型协同工作流 — 数字生命卡兹克 @Khazix0918（11 月 23 日）
- 原帖：https://x.com/Khazix0918/status/2124680457623425334 （已全文深读）
- 精华：按任务分工（Claude 长文与代码主线、GPT 结构化与工具、Gemini 多模态与长上下文检索）、用共享文档交接而非复制对话、重要结论交叉验证、统一提示词模板与命名。个人经验无对照实验；可借鉴分工表与交接格式。

### 59. 开源书《深入理解 AI Agent》3.0 — 李博杰 @bojieli（11 月 22 日）★
- 原帖：https://x.com/bojieli/status/2124348476515959053
- 外部：https://github.com/bojieli/ai-agent-book
- 精华：全书正文+PDF+按章配套代码，10 章、111 个实验，覆盖上下文工程、工具、记忆、评测与多 Agent。系统化教材，适合团队内训与设计评审参考；版本迭代快，注意与当前模型能力对齐。

### 60. 个人 AI 应用技术栈清单 — 陈大黄 @chenxiaohuang（11 月 22 日）
- 原帖：https://x.com/chenxiaohuang/status/2124149148473639082
- 精华：具体选型组合（前端/后端/向量库/部署/观测各层工具名）与取舍理由，属个人经验。可作新项目脚手架对照表，勿照搬未验证的规模结论。

### 61. 一人 AI 做 3D 小游戏免版号过审 — Fini.Yang @FiniYang（11 月 21 日）
- 原帖：https://x.com/FiniYang/status/2124151769257324707
- 原文：https://x.com/FiniYang/status/2123725927414972793 （已全文深读）
- 精华：个人主体纯中文名+只走 IAA 广告可免版号、1 身份证 5 号、4MB 主包红线、胶囊遮挡/单 WebGL 上下文/静音拨片等真机坑、开源插件 dsh-game-studio（15 个 MCP 工具，https://github.com/ZSeven-W/dsh-game-studio ）一句话建游+预审体检+CLI 传体验版、11 张真机截图清单与适龄标雷区。作者自报过审与收入路径，政策以微信官方为准。本批最完整的实操手册（小游戏方向）。

### 62. DBX 数据库客户端 — Scars @scars_tw（11 月 19 日）
- 原帖：https://x.com/scars_tw/status/2123397642094940435
- 外部：https://github.com/t8y2/dbx
- 精华：Tauri+Rust、约 25MB、支持 100+ 数据库、内置 AI SQL 助手、MCP server（npx @dbx-app/mcp-server，含 read_only/safe_write/high_risk_write 权限模式）与 CLI、Docker 自托管。价值是带权限分级的数据库 MCP 接入，生产库务必默认 read_only。

## 第五批主题归纳

护栏与制度是主线：成本护栏进 harness（52）、防认知投降的审查制度（48）、数据库 MCP 权限分级（62）、gflow 的 --no-spend（50）。平台能力更新：MCP sampling/interactive apps（55）、plugins 打包（56）。教材与实操：AI Agent 开源书（59）、小游戏免版号手册（61）。

## 第六批（63–77）

> 注：本批混有旧帖（65 为 5 月 13 日、75 为 10 月 11 日），系收藏顺序而非发帖日期。68–77 首轮记录链接有误，已逐条点开详情页复核重挖，以下为核实版。

### 63. 监督一个比你聪明的人：Agent 与 Lint 工程哲学 — WquGuru @wquguru（11 月 19 日）★
- 原帖：https://x.com/wquguru/status/2123269893588152709 （已全文深读）
- 精华：间接提示词（只给约束与验收，不写步骤）、teach 模式把纠正沉淀为规则、lint 倒金字塔（便宜检查在前、贵验证在后）、验证 CLI 让 Agent 自证、把品味编码为可执行检查。观点+工程经验，harness 设计最值得抄的一篇。

### 64. AI 时代软件工程手册书评 — jexchan @jexchan（11 月 18 日）
- 原帖：https://x.com/jexchan/status/2122924389293535563 （已全文深读）
- 精华：需求/设计/实现/验证四段式、规格先行、测试与可观测性前置、把 Agent 当初级工程师管理（任务切分+审查）。

### 65. Goal-Driven 多 Agent 系统 — lidang @lidangzzz（5 月 13 日）
- 原帖：https://x.com/lidangzzz/status/2054437892618690968
- 外部：https://github.com/lidangzzz/goal-driven
- 精华：目标驱动、长时运行约 100 小时解可验证的复杂编码/数学问题，靠可验证目标+多 Agent 分工+持续自检。作者自夸成分高；关键前提是「只做可验证目标」，勿用于无验收标准任务。

### 66. Claude Code 子 Agent 并行经验 — Xudong Han @XudongHan1（11 月 18 日）
- 原帖：https://x.com/XudongHan1/status/2122807248711114908
- 精华：任务拆分粒度、子 Agent 上下文隔离与结果汇总格式。个人经验观点。

### 67. AI 编程工具工作流 — 晨空 @don_tech1（11 月 17 日）
- 原帖：https://x.com/don_tech1/status/2122658976713785726
- 精华：工具经验帖，数字为个人体感、存疑。

### 68. Claude Code Code Mode — ClaudeDevs @ClaudeDevs（11 月 18 日）
- 原帖：https://x.com/ClaudeDevs/status/2122801681939234950
- 外部：https://code.claude.com/docs/en/code-mode
- 精华：实验性 Code Mode 让 Claude 写 JavaScript 脚本在一步内串联/并行调用多个工具，只把需要的结果带回上下文，减少往返与 token；长命令运行时仍可回复。启用 `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`（文档称需 v2.1.323+、终端版，恢复会话时也须保持开启）；Ctrl+O 查看脚本，权限仍受原有工具权限约束。与第 44 条 Uber Code Mode 呼应。

### 69. 阿里 Open Code Review — José Siles @josesilesIA（11 月 16 日）
- 原帖：https://x.com/josesilesIA/status/2122013045626933360
- 外部：https://github.com/alibaba/open-code-review
- 精华：混合架构=确定性流水线（文件筛选/打包、规则匹配、行级定位）+ LLM Agent，精准行级评论；内置多语言规则（空指针、线程安全、XSS、SQL 注入等）；兼容 OpenAI/Anthropic 接口；`ocr review` 审 diff、`ocr scan` 扫全仓，npm 安装配置 provider/model，也可委派给已有编码 Agent；需 Git≥2.41，Apache-2.0。帖中内部使用规模与 token 数字为转述，未独立验证。

### 70. DeepSeek chat-demo — 黄赟 @huangyun_122（11 月 15 日）
- 原帖：https://x.com/huangyun_122/status/2121894829596815502
- 外部：https://github.com/deepseek-ai/chat-demo
- 精华：纯前端、无自有后端，浏览器直连 DeepSeek API，需填自己的 API Key；可在线用、下载 Release 双击 index.html，或 Node 22.12+pnpm 本地开发。功能含联网搜索、附件与图片、会话管理，数据存浏览器本地，MIT。帖中夸张说法不成立：免部署前端，但仍需 API Key 且按 API 计费/限额。

### 71. LoopX 对照五大原语搭常在线 Agent — Ruiteng Huang @huangruiteng（11 月 15 日）
- 原帖：https://x.com/huangruiteng/status/2121837181249704445
- 外部：https://github.com/loopx-project/loopx
- 精华：五原语映射——Event Inbox→Source State/Projection 分离+CAS Claim/Lease Epoch 防重复领取；Timers→心跳/调度；Memory→持久状态与证据；Permissions→权限门与人工审批；Outbox→带幂等/回执的对外动作。定位跨 Codex/Claude Code/自研 runtime 的语义控制面，本地 SQLite 起步。作者自推项目，benchmark 数字未独立验证；架构映射可借鉴。

### 72. Kiri 替代 Docker Desktop — 晨空 @don_tech1（11 月 15 日）
- 原帖：https://x.com/don_tech1/status/2121850924427571255
- 外部：https://github.com/libracoder/kiri
- 精华：Rust 容器运行时，宣称 Docker Engine 兼容、Kubernetes CRI v1、GPU 直通，支持 macOS/Windows/Linux。纠偏：帖中「900KB」指 kiri-init（PID1）组件而非整套产品；启动/内存数字帖子说法夸张，README 口径更保守（容器启动约 8 倍、守护进程空闲内存约 15MB、VM 空闲约 60 秒自动停），且大文件读写较慢。轻量容器/Agent 沙箱可试，兼容性需验证。

### 73. Anthropic 知识工作插件 — Yarad @Yarad_ai（11 月 14 日）
- 原帖：https://x.com/Yarad_ai/status/2121595480094167435
- 外部：https://github.com/anthropics/knowledge-work-plugins
- 精华：11 个插件（productivity、sales、customer-support、product-management、marketing、legal、finance、data、enterprise-search、bio-research、cowork-plugin-management），每个打包 skills+slash commands+connectors（MCP）+子代理，均为 Markdown/JSON、无需写代码。主打 Claude Cowork，也兼容 Claude Code；可改 .mcp.json 换连接器、往 skill 文件加公司语境。Apache-2.0；仓库现已有更多目录。

### 74. Agent Substrate：挂起/恢复解决空闲占资源 — 山景城小路 @Zen_with_AI（11 月 15 日）
- 原帖：https://x.com/Zen_with_AI/status/2121816601926472023
- 外部：https://github.com/agent-substrate/substrate
- 精华：Agent 90–95% 时间空闲等 LLM/工具/审批（经验估算），K8s 长生命周期 Pod 为空闲买单；Substrate 把大量有状态 actor 多路复用到少量 warm worker Pod，空闲挂起、请求时恢复，RAM+文件系统快照全状态持久，宣称 10–30 倍超售（演示口径）。安全：每 actor 独立 gVisor/microVM 沙箱、短期 SPIFFE 证书、沙箱内零凭据（出口网关外部注入）、默认拒绝网络。框架无关（OCI 镜像），兼容 ADK/LangChain/Claude Code/Codex/MCP。

### 75. Claude 20 个少有人知的功能（西语长文）— angel @angeldot_（10 月 11 日）
- 原帖：https://x.com/angeldot_/status/2109284255939297357
- 精华：功能地图——上下文与记忆（Projects、记忆、长上下文、文件上传）、联网与研究、产出（Artifacts、代码执行/数据分析、图表、文档生成）、连接与自动化（MCP、Drive/Gmail/日历集成）、风格与提示、多模态与协作。经验清单，可用性随订阅档位与地区变化。

### 76. Always-on Agents 五部件 — meng shao @shao__meng（11 月 14 日）
- 原帖：https://x.com/shao__meng/status/2121427594260398327
- 精华：解读 Anthropic《Building always-on agents》：收件箱（事件入口/去重/领取）、计时器（心跳/定时唤醒）、记忆（跨会话持久状态）、权限（工具白名单/人工审批门）、发件箱（对外动作可靠投递/幂等）。价值在边界与失败语义明确，可用队列+定时任务拼。与第 71 条同一原语体系互为对照。

### 77. 所有代码都是垃圾代码（除了我的）— 刘老板 @leo_xiaolei（11 月 12 日）
- 原帖：https://x.com/leo_xiaolei/status/2120808164962525310
- 精华：Lauren Tan（poteto）演讲译文。核心方法：每次纠正 Agent 都沉淀为确定性检查（lint 规则/类型/测试/API 与架构约束），而非往 AGENTS.md/注释里加话；代码库是 Agent 最大输入，坏模式会被照搬，须像园艺除草。实例：禁产品代码用 useEffect、目录分 electron-main/renderer 并用依赖图拦截跨界导入、禁 99% 注释。验证占大头 token：运行时验证（CDP+功能地图+自定义 CLI）、截图/视频/图表、TLA+ 模型检查、Lean 证明、Bombadil UI 属性测试。演讲自述数字（个人月约 3000 PR、团队约 1.1 万 PR、回退率约 0.5%）未独立验证。与第 63 条同源。

## 第六批主题归纳

验证工程是主线：间接提示词+lint 倒金字塔+验证 CLI（63/77）、规格先行四段式（64）、只做可验证目标（65）、常驻 Agent 五件套（76）、短命 Agent 的基础设施重构（74）。

## 第七批（78–92，已逐条核实）

### 78. 斯坦福 CS329Z Engineering AI Agents — Tao Wang @Tao100086（11 月 11 日）
- 原帖：https://x.com/Tao100086/status/2120371189134864565
- 外部：https://cs329z.stanford.edu/
- 精华：Diyi Yang、Michael Ryan（DSPy）、John Yang（SWE-bench）授课；主线从单模型转复合 AI 系统：提示/上下文工程、工具与 MCP、记忆、评估与可靠性、多 Agent、部署成本与安全；19 讲视频、讲义与作业（如用 DSPy 优化提示）。适合当学习路线。

### 79. 官方提示词实验数据 — 也无风雨也雾晴 @t20000622yy（11 月 11 日）
- 原帖：https://x.com/t20000622yy/status/2120514652308418645
- 精华：官方提示词指南数据——加「代码库归你管」类所有权提示，主动整合重复代码比例 <10%→近 50%，代价输出 token 约 +70–80%；加「任务没做完别停」，提前结束约减半，代价 token 约 +30%。帖子漏了成本，属选择性转述；用这类提示要算 token 账。

### 80. Goal-Driven 自推 — lidang @lidangzzz（10 月 18 日）
- 原帖：https://x.com/lidangzzz/status/2111668872742871498
- 外部：https://github.com/lidangzzz/goal-driven
- 精华：与第 65 条同项目。可借鉴目标可验证+验证者独立+长跑；效果宣称无第三方验证，存疑。

### 81. Aexus 多 Agent 协作 IDE — JavenD @daijunfanabc（11 月 11 日）
- 原帖：https://x.com/daijunfanabc/status/2120318967839592951
- 外部：https://github.com/Daijunfan/Aexus-Code
- 精华：VS Code 分支，Governor/Manager/Employee 三层角色，CLI 优先、桌面/Web、本地/SSH，宣称接入 8 种引擎，任务看板与终端可视化。星数约 40，早期自推，成熟度存疑。

### 82. DeepSeek Harness 教程长文 — Leaf Yeah! @leaf_sanren（11 月 9 日）
- 原帖：https://x.com/leaf_sanren/status/2119784114232729950
- 精华：四模式按自主度分档、八条斜杠指令管会话/上下文/工具/权限、15 插件覆盖搜索/浏览器/文件/记忆/代码审查，含安装配置步骤。教程价值在清单与步骤；文中增长数字无出处。

### 83. Codex 开源旧闻 — Amir Ghasemi @amir_ghm（11 月 9 日）
- 原帖：https://x.com/amir_ghm/status/2119746840887537800
- 精华：openai/codex 确为开源终端编码 Agent，但早已开源，帖子把旧闻当新闻，无新信息。

### 84. MiniMax mcode-stack — Xudong Han @Xudong07452910（11 月 10 日）
- 原帖：https://x.com/Xudong07452910/status/2119968785545236613
- 外部：https://github.com/MiniMax-AI/mcode-stack
- 精华：MiniMax Code 团队自用 workflows+skills 开源：任务分工/交接、共享 Monorepo、开放任务池、提交与 Review 规范、Harness 工程实践，可直接安装套用。

### 85. Anthropic 内部团队用 Claude Code 实录 — 三个三 @3three_AI（11 月 9 日）
- 原帖：https://x.com/3three_AI/status/2119682650365403149
- 外部：https://claude.com/resources/articles/how-anthropic-teams-use-claude-code
- 精华：工程写代码/查日志、数据写 SQL 与分析、产品做原型、法务/运营处理文档；共性是给足上下文、拆小任务、人工验收。案例集非系统教材。

### 86. Fable/Mythos 5.2 发布 — Claude @claudeai（11 月 10 日）
- 原帖：https://x.com/claudeai/status/2119867132452221045
- 精华：RoboDojo 双臂仿真机器人基准称超多数专用系统、未专门训练也能泛化；同串讲编码/长程任务提升。官方自测，待第三方复现。

### 87. Orbi 黑灯工厂与 HelixHarness — Larry说 @xqliu（11 月 9 日）
- 原帖：https://x.com/xqliu/status/2119638610538529006
- 外部：https://orbi.build/zh/
- 精华：人只写 Issue+定版本号，Orbi 自动写代码→开 PR→合并→打 tag→发 Release；HelixHarness 管需求到 Review，Orbi 管 Issue 到发版。官网自述，全自动合并/发版的风险与失败率未披露，营销成分高。

### 88. 部门用 Multica 接飞书 — Yanhua @yanhua1010（11 月 7 日）
- 原帖：https://x.com/yanhua1010/status/2118622897870934048
- 精华：短帖，信息量低：多 Agent 平台在企业内扩散、入口在飞书。个人观察。

### 89. Claude Duet 语音陪聊派活 — Zondark @ZondarkAI（11 月 5 日）
- 原帖：https://x.com/ZondarkAI/status/2118036769988075641
- 精华：分工机制——对话 Agent 只陪聊/澄清/派单不下场，后台执行 Agent 并行干活，聊完活已做完。单人实测，效果主观。

### 90. 成人向（只登记）— @rockyanock（10 月）
- 原帖：https://x.com/rockyanock/status/2116058439193595967 ，未深读。

### 91. 阿里云《AI Agent Handbook》— meng shao @shao__meng（10 月 30 日）★
- 原帖：https://x.com/shao__meng/status/2115975663148765204
- 外部：https://github.com/aliyun/ai-agent-handbook
- 精华：4.7k 星、Apache-2.0、每周更新，30 章五篇——架构、构建（Harness 为核心）、运行（异步/多 Agent/分布式）、治理（可见/边界/上线验证）、调优+实践案例；另有工程难题库、在线实验、中英文 PDF。本批最可直接用的资料之一。

### 92. 主 Agent 只指挥实测 — 芋头 Leohearts @TaroLeohearts（10 月 30 日）
- 原帖：https://x.com/TaroLeohearts/status/2115960126217900081
- 精华：主 Agent 不下场、全部委派 subagent 后，一个 session 一天烧 1.5B token；对国产模型提升明显、可 24h 自监管闭环+另一模型做 advisor；但作者自认换好模型仍最有效。评论补充：交接黑盒、须限审核轮次（如 ≤3 轮）防 token 爆炸。数字自述存疑。

## 第七批主题归纳

教材与手册：CS329Z 课程（78）、阿里云 Agent Handbook（91）、Anthropic 内部实录（85）。方法：提示词所有权/不停工的收益与 token 成本（79）、主 Agent 只指挥的 token 爆炸与审核轮次上限（92）、对话/执行分离（89）。团队实践：mcode-stack（84）。

## 最后一批（93–120，已到末尾）

### 93. 生活只登记 — 花果山大圣 @shengxj1（10 月 26 日）
- 原帖：https://x.com/shengxj1/status/2114511718693142781 ，红果短剧观后感。

### 94. Claude Code 团队代码审查 — nk @nicongdev（10 月 26 日）
- 原帖：https://x.com/nicongdev/status/2114631372568760422
- 精华：与第 43 条同源（Addy 转述 Anthropic 实践）：Claude 写约 90% 代码、PR 翻倍、回滚降 40%+（自报）；分层审查——作者自审、AI 审查、人工审查、CI/测试门、CODEOWNERS 与风险分级，小 PR 快合、大改严审。

### 95. 6 个月 AI 工程师路线 — Suraj Sharma @suraj_sharma14（10 月 12 日）
- 原帖：https://x.com/suraj_sharma14/status/2109615202371252261
- 精华：阶段路线——上下文工程与 token 经济学、工具与 MCP、记忆与 RAG、评估、部署与成本，每阶段配实作项目。观点型路线图。

### 96. Postgres 插件替代外挂 — 陈大黄 @realchendahuang（10 月 25 日）
- 原帖：https://x.com/realchendahuang/status/2114145162406535218
- 精华：与第 11 条同线：pgmq 代队列、pgvector 代向量库、PostGIS、pg_cron、TimescaleDB，一库多用减运维；高吞吐/专用场景仍需专用系统。

### 97. Anthropic sandbox-runtime 开源 — cxuan @criscxuan（10 月 24 日）★
- 原帖：https://x.com/criscxuan/status/2113809281661514182
- 外部：https://github.com/anthropics/sandbox-runtime
- 精华：OS 级文件系统+网络限制、无需容器，macOS Seatbelt/Linux bubblewrap，npm 安装，`srt` 命令包装任意进程，Claude Code 沙箱同源。给 Agent 做沙盒的现成件。

### 98. 成人向只登记 — Ding @dingyi（10 月 23 日）
- 原帖：https://x.com/dingyi/status/2113435255717965941 ，未深挖。

### 99. Pi+DeepSeek 垂直个人代理 — 郭宇 @turingou（10 月 21 日）
- 原帖：https://x.com/turingou/status/2112776389908902224
- 精华：价值在刚需且大模型拒答的空间。观点文，无方法数字。

### 100. 生活只登记 — 尤雨溪 @yuxiyou（10 月 22 日）
- 原帖：https://x.com/yuxiyou/status/2113168756503642172 ，感慨短帖。

### 101. open-claude-ui 逆向还原 — 飞翔的企鹅x @BystAnd3rs（10 月 16 日）
- 原帖：https://x.com/BystAnd3rs/status/2110923127337226254
- 外部：https://github.com/Caho1/open-claude-ui
- 精华：逆向 Claude 桌面端，30 个 React 组件、8 项交互物理算法、3000+ 行手册，含新版颜色等细节。价值在交互逻辑与动效算法。

### 102. 同 101 转述 — Kxians @xulijian1994（10 月 15 日）
- 原帖：https://x.com/xulijian1994/status/2110590027453669498 ，精华见 101。

### 103. Maka 重写 Rust+GPUI — AstroHan @AstroHanRay（10 月 15 日）
- 原帖：https://x.com/AstroHanRay/status/2110564255158452368
- 精华：Electron 多 Session 资源占用大，改原生 Rust+GPUI 为几十至上千 Agent 并行做准备。自推项目，无性能数据。

### 104. 成人向只登记 — 傲慢 @bei351009016（10 月 15 日）
- 原帖：https://x.com/bei351009016/status/2110524053559652818 ，未深挖。

### 105. 防封号工具 Baga — 赵纯想 @chunxiangai（10 月 12 日）
- 原帖：https://x.com/chunxiangai/status/2109317576123904386
- 精华：短帖带链接，信息量低，效果无验证，营销存疑。

### 106. RelayKit 格式转换 Go 包 — 离离子 @Ion_Mio_（10 月 9 日）
- 原帖：https://x.com/Ion_Mio_/status/2108570520157626385
- 精华：New API 格式转换拆成独立 Go 包，支持 OpenAI Chat/Responses、Claude、Gemini 互转，可直接引入少造轮子。做模型中转站可参考。

### 107. AI 工作流竞争力 — AlexZ @blackanger（9 月 9 日）
- 原帖：https://x.com/blackanger/status/2097532661350994427
- 精华：建议提升 AI 工作流但不共享；腾讯 teamai-cli 把团队工作流产品化。观点文。

### 108. Pi 扩展推荐 — 炎朗 Gavin @cdexsta（8 月 30 日）
- 原帖：https://x.com/cdexsta/status/2093933626035437929
- 精华：pi-web-access 全家桶（搜索/抓取/克隆仓库/PDF/视频理解）等扩展，称速度快省 token。个人实测，无对照。

### 109. Airgorah WiFi 工具 — 鸟哥 @NFTCPS（8 月 29 日）
- 原帖：https://x.com/NFTCPS/status/2093544195160228071
- 精华：aircrack-ng 图形界面、Rust、仅 Linux，可抓流量/列设备/抓握手包。双刃剑，仅限自有网络测试；帖子有贩卖焦虑成分。

### 110. Oracle Always Free VPS — Michael Guo @Michaelzsguo（8 月 28 日）
- 原帖：https://x.com/Michaelzsguo/status/2093099274015793284
- 精华：2 OCPU Ampere A1、12GB 内存、200GB 块存储、月 10TB 出站（帖时口径），够个人项目/Docker/自建服务；注册有地区与容量限制。

### 111. Edgechat 跑在 Cloudflare 边缘 — lumxss @bkdgiffug（8 月 28 日）
- 原帖：https://x.com/bkdgiffug/status/2093218270060982364
- 精华：Workers 逻辑+D1 数据+KV 缓存+R2 文件+Durable Objects 实时状态，Vue3 前端，GitHub Actions 一键部署。免费额度与规模上限未提。

### 112. 系统设计开源笔记 — lumxss @bkdgiffug（8 月 28 日）
- 原帖：https://x.com/bkdgiffug/status/2093280177627230522
- 精华：114k 星系统设计资料（帖时口径）；作者质疑面试死磕系统设计与实际工作脱节。与第 8 条同类。

### 113. ELI5 可视化解释 Skill — GoFly @GoGoFly23（8 月 25 日）
- 原帖：https://x.com/GoGoFly23/status/2092255209359864186
- 精华：Anthropic 内部高频 Skill，输入概念自动生成 HTML，大图少文字解释原理。转述演示。

### 114. 热核代码审查 Skill — Viking @vikingmute（8 月 25 日）
- 原帖：https://x.com/vikingmute/status/2092059170812108811
- 精华：结构简化优先，主动找能让分支/helper/mode/条件整体消失的重构，严苛质量门。可直接借鉴到 Review 提示词。

### 115. GitHub harness 实战推荐 — astaxie @astaxie（7 月 29 日）
- 原帖：https://x.com/astaxie/status/2082271604328030489
- 精华：短推荐帖，价值在所链文章本身。

### 116. 10 个免费替代付费产品仓库 — roman @Nozelcode（7 月 28 日）
- 原帖：https://x.com/Nozelcode/status/2081822520991265097
- 精华：yt-dlp 等开源工具替代订阅服务；标题党夸大，清单本身实用。

### 117. Pi Agent 手把手教程 — Cell 细胞 @cellinlab（5 月 26 日）
- 原帖：https://x.com/cellinlab/status/2059213908091539627
- 精华：让 Codex 帮忙学习后做成在线教程+文档源码，从零实现 AI Agent。教程型资源。

### 118. FastAPI 最佳实践教程 — 1024 @xiaohua_888（2025 年 12 月 22 日）
- 原帖：https://x.com/xiaohua_888/status/2003295243882377560
- 精华：异步 I/O、性能与生产实践教程推荐；性能媲美 Go 为常见夸大，视负载而定。

### 119. 远程工作清单（存疑）— 狮国游民 @SgLittlesmart（2025 年 3 月 6 日）
- 原帖：https://x.com/SgLittlesmart/status/1897090819842265134
- 精华：高时薪无经验说法高度存疑，属引流帖，勿轻信。

### 120. 哈佛 CS50 推荐 — lidang @lidangzzz（2024 年 9 月 24 日，末尾）
- 原帖：https://x.com/lidangzzz/status/1838287793119989788
- 精华：David Malan 授课，计算机导论入门推荐，口碑俱佳。

---

# 全篇总归纳（120 条）

## 你收藏的主线，一句话

你存的不是杂帖，是一套 **Agent 工程化** 的拼图：编排、上下文、评测、护栏、数据层、skills 治理。反复出现的作者与主题说明你的关注点很集中——怎么让 Agent 长时间、可验证、低成本地干活，而不是追新模型。

## 知识地图（按主题串条目）

1. **编排与多 Agent**：动态 workflow 六模式（37）、Orca 四件套（23/26）、noodle 通宵工厂（1）、session-master-kit 台账交接（5）、主 Agent 只指挥的 token 代价（92）、对话/执行分离（89）、三模型分工（58）。
2. **上下文与记忆**：Compaction 可恢复性（4）、Hindsight 跨 harness 记忆（41）、状态外置+历史可查（4/5/19）。
3. **评测与验证**：eval-builder（31）、DeepEval 指标目录（40）、Uber 轨迹评测+消融（44）、lint 倒金字塔+验证 CLI（63/77）、只做可验证目标（65/80）、验收测试先行（24）。
4. **护栏与安全**：setup 而非 prompt（24）、成本护栏进 harness（52）、garak/Promptfoo 红队（9/30）、sandbox-runtime（97）、数据库 MCP 权限分级（62）、--no-spend（50）、gstack guard（34）。
5. **数据层**：PG 全家桶（11/96）、PG 状态+DuckDB 算力（13）、DuckDB 专题（7/10/12/14）、RAG 八架构与 RAGFlow（2/3）。
6. **Skills 治理与常驻 Agent**：Uber 分层分发（44）、plugins 打包（56/73）、always-on 五部件（71/76）、Agent Substrate 挂起恢复（74）、K8s 不适合短命 Agent（74）。
7. **生成式 UI**：Intelligent UI 受控渲染（18/42）、open-claude-ui 交互逆向（101）。
8. **教材与手册**：阿里云 Agent Handbook（91）、《深入理解 AI Agent》（59）、CS329Z（78）、Anthropic 内部实录（85）。
9. **认知与变现**：先卖后建（17）、Elad Gil 组织重构（20）、防认知投降（48）、野心瓶颈与实验漏斗（36）。

## 最值得先落地的 5 件（按性价比）

1. **check.sh + Stop hook + CI 同一套检查**（24）：验收测试先行、测试目录禁改、连败放行防死循环。立刻能用。
2. **纠正沉淀为确定性检查**（63/77）：每次纠正 Agent 就加一条 lint/类型/测试，不往 AGENTS.md 堆话。
3. **成本与权限护栏进 harness**（52/24/62）：预算上限、工具白名单、不可逆操作 deny、数据库默认只读。
4. **评测集先行**（31/40/44）：历史 PR/真实轨迹转 eval，改 prompt/skill 前后用数字说话，70–90% 通过率比 100% 有信息量。
5. **PG+DuckDB 数据底座**（11/13）：状态记忆进 PG，探索计算下放 DuckDB，别一上来上重型数仓。

## 标注与未尽事项

- 成人向/纯生活条目只登记未深挖（54、90、93、98、100、104 等）。
- 26/28/29/32 四篇长文已补读全文并更新对应条目。
- Likes 标签未整理；整理期间顶部新增 1 条收藏未纳入。
- 多条数字为作者自报/营销口径，已逐条标注存疑，不要直接引用到对外材料。

