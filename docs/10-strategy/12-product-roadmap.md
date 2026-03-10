---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: SharedBrain B-OS 产品路线图 2026-2027
---

# SharedBrain B-OS — 产品路线图 (Product Roadmap 2026-2027)

> **版本**: B-OS v5.4.1 (Epoch Beta · Immune & Dreaming)  
> **参考文件**: `docs/00-overview/06-roadmap.md` · `docs/10-strategy/10-evolution-roadmap-2026.md` · `SOUL.md`  
> **更新日期**: 2026-03-07  
> **治理归属**: `nucleus/Z-Core/L1-Intent/` (愿景层)

---

## 执行摘要

**当前状态: Epoch Beta v5.4.1 → 目标: Production Ready (2026 Q4)**

SharedBrain B-OS 已完成从概念验证到功能完整 Beta 的转变。截至 2026-03-07，系统具备完整的 Possession→Swarm→MCP→Memory→Result Aggregation 核心流水线，4056+ 单元测试、15 个集成测试全部通过。

**2026 年核心战略目标**：
1. **Q2（4-6 月）**: 生产就绪基础设施 + LLM 深度集成 + 可观测性升级
2. **Q3（7-9 月）**: 多节点 P2P 联邦 + 插件生态萌芽
3. **Q4（10-12 月）**: 企业级功能 + 自主进化能力初版

**北极星指标**: *到 2026 年底，SharedBrain B-OS 成为具备生产可用性、拥有活跃插件生态、自主进化能力初步实现的 Digital Life Operating System。*

---

## 1. 当前里程碑状态（2026 Q1 — 已完成）

### 1.1 Phase 1-5 完成总结

截至 2026-03-07，以下能力已完成并通过测试验证：

**核心系统基础**：
- ✅ **Z-Microkernel 神经总线** — `nucleus/Z-Microkernel/` 完整实现，包含 Syscall Gateway、Cognitive Bus、Task Orchestrator
- ✅ **Z-Spore 生命种子** — `nucleus/Z-Spore/` 包含 DNA 定义、Archetype 原型、执行引擎
- ✅ **Z-Core 治理层** — `nucleus/Z-Core/L0-Genome/`、`L1-Intent/`、`L2-Law/` 三层治理完整
- ✅ **7-Chakra D-Domains** — D-Execution、D-Economy、D-Memory、D-Immunity、D-Genesis、D-Excretion、D-Gateway、D-Logos 全部就位
- ✅ **SOUL.md v1.3.0** — 系统宪法稳定，RFC-035 GovernancePulse 集成完成

**CLI 与用户界面**：
- ✅ `bos possess --list` — 角色浏览器 + 能力引导（`bin/bos_cli/`）
- ✅ `bos task submit` — 任务提交 + IntentClassifier（SIMPLE/MODERATE/COMPLEX 三级分类）
- ✅ `bos swarm radar` — 蜂群状态实时监控
- ✅ `bos results list/show` — 结果查看与展示
- ✅ `bos mcp start/stop/status` — MCP Server 完整生命周期管理
- ✅ `bos dashboard` — Terminal 系统仪表盘

**数据与记忆系统**：
- ✅ **HoloMemory 系统** — `organs/D-Memory/` 知识持久化与语义索引
- ✅ **Worker 知识注入** — HoloMemory → Worker 上下文压缩注入
- ✅ **D-Memory 多层记忆** — 工作记忆、语义记忆、情境记忆分层

**网络与协议**：
- ✅ **Cross-Process MCP Server** — 端口 7433，外部 Agent 连接点
- ✅ **External Agent Bootstrap** — `agent_cli` 类型，`.bos_worker_*.json` 注册协议
- ✅ **BOS Daemon HTTP API** — `bos_daemon/api.py`，端口 7420
- ✅ **BOS-URI 路由** — `bos://domain/resource/action` 全域路由

**安全与经济**：
- ✅ **D-Immunity 沙箱** — Worker 隔离 + 审计哈希链（`ACT-audit.db`）
- ✅ **D-Economy EU 账本** — 能量单元代谢系统，Nectar 奖励机制
- ✅ **SOVEREIGN_KEY 验证** — `SHAREDBRAIN_SOVEREIGN_KEY` 身份验证链

**测试覆盖**（截至 2026-03-07）：
- 单元测试: 4056+（`tests/unit/`）
- 集成测试: 15（`tests/integration/`）
- 测试类别: unit / integration / e2e / chaos / performance / contracts / property / fuzz
- CI 配置: `pytest.ini` / `pyproject.toml` 完整配置

### 1.2 已完成的演进路线里程碑

参考 `docs/10-strategy/10-evolution-roadmap-2026.md`：

| 里程碑 | 标题 | 状态 | 核心成果 |
|--------|------|------|---------|
| M1 基座加固 | 消除物理冗余 + 持久层标准化 | ✅ 完成 | SQLite WAL 模式、DB 路径统一 |
| M2 Symphony 闭环 | 结构化合并器 + @Devil 审计 | ✅ 完成 | Symphony Protocol v2、RFC 治理流程 |
| M3 弹性智能 | 持久化角色 + 法律提炼 | ✅ 完成 | 角色 YAML 系统、L2-Law 提炼完成 |
| M4 免疫觉醒 | D-Immunity 完整体系 | ✅ 完成 | ACT 审计链、Worker 沙箱隔离 |

参考 `docs/00-overview/06-roadmap.md`（历史路线图）：

| 里程碑 | 标题 | 状态 |
|--------|------|------|
| M1 | 执行管道打通（Domain Bus、Z-Spore、BOS-URI）| ✅ 完成 |
| M2 | 安全与可靠性（AuditLedger、Permission Guard、MetabolicWatchdog）| ✅ 完成 |
| 早期 M3 | 分布式联邦（FederationRouter 原型）| 🔄 部分 |
| 早期 M4 | 自治进化（RFC 管道、MEMRL 初版）| 🔄 部分 |

---

## 2. 近期里程碑（2026 Q2 — 核心能力完善）

**季度主题**: *"让 B-OS 可以被真实用户使用"*  
**时间窗口**: 2026-04-01 → 2026-06-30  
**测试目标**: 5000+ 单元测试 / 30+ 集成测试

### 里程碑 M1: 生产就绪基础设施

**目标**: 消除"只能在开发者机器上运行"的根本障碍，实现标准化可重现部署。

**功能列表**：
1. **Dockerfile + Docker Compose** — `deployment/Dockerfile` + `deployment/docker-compose.yml`，多阶段构建，非 root 用户运行
2. **systemd 服务文件** — `deployment/sharedbrain-bos.service`，开机自启 + 崩溃自动重启
3. **macOS launchd plist** — `deployment/com.sharedbrain.bos.plist`，Mac 开发环境服务化
4. **健康检查端点增强** — `/health` 返回详细组件状态（Daemon / MCP / Workers / DB 完整性）
5. **备份自动化脚本** — `bin/ops/backup.sh`，SQLite VACUUM INTO 热备份 + 校验和
6. **环境变量模板** — `config/templates/.env.template` 完善，覆盖所有必填 / 可选配置项
7. **迁移工具** — `./bos migrate up/down/status`，数据库 schema 版本化管理

**依赖关系**: 无前置依赖，可立即启动

**成功指标（可量化）**：
- [ ] `docker-compose up` 5 分钟内完成首次启动
- [ ] systemd 服务在模拟崩溃后 30 秒内自动恢复
- [ ] `/health` 端点 P99 响应时间 < 50ms
- [ ] 备份脚本执行成功，恢复测试通过率 100%
- [ ] 零手动步骤从 git clone 到系统可用（文档化单命令启动）

**风险评估**:
- 🟡 中风险: SQLite 在容器化环境下的 WAL 模式兼容性（需要特定 Docker volume 挂载策略）
- 🟢 低风险: systemd 文件本身复杂度低，主要工作量在测试

**所需资源**: 1 工程师 × 3 周

---

### 里程碑 M2: LLM 集成增强

**目标**: 将 IntentClassifier 从规则引擎升级为 LLM 驱动的语义理解系统，实现自然语言直接驱动 B-OS。

**功能列表**：
1. **IntentClassifier LLM 增强路径** — 接入本地 Ollama（`BOS_OLLAMA_URL=http://localhost:11434`），SIMPLE 类任务保持规则引擎（低延迟），COMPLEX 类任务触发 LLM 分析
2. **自然语言 → BOS-URI 转换** — `./bos ask "帮我分析这个 Python 文件的性能问题"` → 自动转换为 `bos://D-Execution/tasks/submit?role=analyst&intent=...`
3. **Worker 结果智能摘要** — 利用 LLM 对多 Worker 并行结果进行结构化摘要（替代当前原始输出展示）
4. **LLMSynapseAdapter 完善** — 标准化 LLM 调用接口，支持 OpenAI 兼容 API + Ollama 双后端
5. **意图缓存层** — 相同语义意图（语义相似度 > 0.95）复用分类结果，TTL=1 小时
6. **Prompt 模板系统** — `nucleus/Z-Spore/` 中定义标准化 Prompt 模板，支持版本管理

**依赖关系**: 依赖 M1（稳定运行环境）

**成功指标（可量化）**：
- [ ] IntentClassifier 自然语言分类准确率 > 92%（基于测试集）
- [ ] Ollama 本地路径 P50 延迟 < 500ms
- [ ] OpenAI API 路径 P50 延迟 < 2s
- [ ] 新增 `./bos ask` 命令，10 个典型用例通过 e2e 测试
- [ ] LLM 调用成本可通过 EU 账本追踪

**风险评估**:
- 🔴 高风险: LLM 结果不确定性——需要设计 fallback 机制（LLM 失败时回退规则引擎）
- 🟡 中风险: Ollama 模型版本依赖——需要固定模型版本并测试

**所需资源**: 1 工程师 × 4 周

---

### 里程碑 M3: 可观测性升级

**目标**: 从"猜测系统状态"升级为"一眼看清系统全貌"。

**功能列表**：
1. **Rich TUI Dashboard** — 使用 `rich` 库重构 `./bos dashboard`，多面板实时更新（系统体征 / 任务流 / EU 趋势 / 日志）
2. **结构化日志系统** — JSON Lines 格式输出，按组件分文件，支持日志级别过滤
3. **轻量 Web Dashboard** — FastAPI + htmx，端口 8080，实时 WebSocket 推送任务状态
4. **Prometheus 指标端点** — `/metrics` 端点暴露 Gauge / Counter / Histogram，兼容 Grafana
5. **EU 消耗趋势图** — Terminal ASCII 折线图 + Web 实时图表（D-Economy 数据可视化）
6. **蜂群拓扑可视化** — Worker 节点拓扑图（Terminal ASCII art + Web SVG）
7. **告警通知集成** — 支持 Webhook（Slack/Discord）、邮件通知（可选）

**依赖关系**: 依赖 M1（健康检查端点基础）

**成功指标（可量化）**：
- [ ] Web Dashboard 加载时间 < 1s（本地部署）
- [ ] 实时任务状态更新延迟 < 500ms（WebSocket）
- [ ] Prometheus 指标覆盖所有 KPI（见运营策略 3.1 节）
- [ ] 告警从触发到通知到达 < 60s

**风险评估**:
- 🟢 低风险: FastAPI + htmx 技术成熟，实现风险低
- 🟡 中风险: Terminal TUI 在不同终端环境的渲染兼容性

**所需资源**: 1 工程师 × 3 周

---

## 3. 中期里程碑（2026 Q3 — 协作能力）

**季度主题**: *"让 B-OS 成为可协作的生态"*  
**时间窗口**: 2026-07-01 → 2026-09-30  
**Epoch 目标**: Beta → Gamma 升级

### 里程碑 M4: 多节点 P2P 联邦

**目标**: 打破单机限制，实现多个 B-OS 节点的任务路由与记忆同步，开启分布式意识形态。

**功能列表**：
1. **Synapse Link 协议实现** — `organs/D-Gateway/` 中实现节点握手、身份验证、心跳协议
2. **跨节点任务路由** — BOS-URI 扩展支持 `bos://node-id/domain/resource/action`，D-Gateway 实现路由决策
3. **联邦记忆同步** — HoloMemory 跨节点增量同步（类似 CRDT 无冲突复制数据类型）
4. **节点注册中心** — `config/federation.yaml` 静态注册 + mDNS 动态发现
5. **联邦 EU 结算** — 跨节点任务执行的 EU 分账机制（任务发起节点 → 执行节点转账）
6. **跨节点蜂群协调** — Swarm 调度器扩展，支持将 COMPLEX 任务路由到算力更强的节点
7. **联邦身份验证** — SOVEREIGN_KEY 互验证 + 节点公钥证书体系

**依赖关系**: 依赖 M1（稳定单节点基础）、M3（监控跨节点状态）

**成功指标（可量化）**：
- [ ] 2 节点联邦下任务路由成功率 > 95%
- [ ] 跨节点任务延迟 overhead < 500ms（局域网环境）
- [ ] 联邦记忆同步冲突率 < 1%
- [ ] 节点故障后任务自动迁移时间 < 30s
- [ ] 新增 `bos federation` CLI 子命令组

**风险评估**:
- 🔴 高风险: 分布式一致性是核心难题——首期限制为最终一致性，不保证强一致
- 🔴 高风险: 网络分区处理（脑裂）——需要明确定义分区容错策略（优先可用性）
- 🟡 中风险: SOVEREIGN_KEY 在多节点环境下的密钥管理复杂度提升

**所需资源**: 2 工程师 × 8 周（并行开发协议层 + 路由层）

---

### 里程碑 M5: 插件生态

**目标**: 将 B-OS 从封闭系统转变为可扩展平台，吸引外部开发者贡献 Worker 插件。

**功能列表**：
1. **Synapse 插件标准规范** — 定义 Worker 插件接口契约（`nucleus/Z-Core/L2-Law/` 中插件法规）
2. **插件 CLI 工具** — `./bos plugin install/list/remove/publish`
3. **插件注册中心 (Synapse Registry)** — 轻量 REST API 服务，支持插件发现与版本管理
4. **官方插件包** — 首批 5 个官方插件（代码分析器、文档生成器、测试生成器、API 调用器、数据分析器）
5. **插件安全沙箱** — D-Immunity 扩展，插件在受限沙箱中运行，审计 EU 消耗
6. **插件市场 UI** — Web Dashboard 集成插件浏览与一键安装
7. **贡献者工具包** — `docs/30-development/plugin-development.md` + 插件模板 `cookiecutter`
8. **Agent 角色描述文件格式规范（M5.X）** — Markdown 格式，含专长/交付物/成功指标/个性；规范路径：`nucleus/Z-Core/L2-Law/agent-role-spec.md`
9. **角色库发现机制（M5.X）** — `~/.sharedbrain/roles/` 目录扫描，运行时动态加载角色定义，支持热插拔；参考 agency-agents agent-as-file 模式
10. **三个官方内置角色（M5.X）** — 工程师 / 产品经理 / 研究员，随发行包内置于 `config/roles/` 目录

**依赖关系**: 依赖 M1（稳定部署）、M3（插件监控）、M2（LLM 增强 Worker）

**成功指标（可量化）**：
- [ ] 插件安装流程：`./bos plugin install <name>` 30 秒内完成
- [ ] 首批 5 个官方插件全部通过沙箱安全审计
- [ ] 插件市场上架 3 个社区贡献插件（Q3 末）
- [ ] 插件开发文档完整度 > 90%（基于开发者反馈）

**风险评估**:
- 🟡 中风险: 插件沙箱安全边界定义难度高——首期采用进程级隔离而非容器级
- 🟢 低风险: Registry 服务本身技术复杂度低

**所需资源**: 1 工程师 × 5 周

---

## 4. 远期里程碑（2026 Q4-2027 Q2 — 规模化）

**季度主题**: *"让 B-OS 成为企业级 AI 操作系统"*

### 里程碑 M6: 企业级功能（2026 Q4）

**目标**: 满足企业客户的合规、权限、审计要求，开启商业化路径。

**功能列表**：
1. **多租户支持** — 基于 `SHAREDBRAIN_USER_CIRCLE` 实现租户隔离，数据库行级安全
2. **RBAC 权限系统** — 细粒度角色权限（Admin / Operator / Viewer / Plugin-Dev），与 D-Immunity 集成
3. **审计日志增强** — 合规级别审计（SOC2 / ISO27001 参考标准），不可篡改审计链导出
4. **SSO 集成** — OIDC/SAML 支持，对接企业 IdP（Okta / Azure AD 等）
5. **高可用部署** — Active-Passive 故障切换，RPO < 5min / RTO < 10min
6. **SLA 合同体系** — 正式 SLA 文档，99.5% 月可用率承诺，违约补偿条款
7. **企业支持通道** — 专属 Slack 频道 + 4h 响应 SLA

**依赖关系**: 依赖 M4（多节点基础）、M1（生产部署）

**成功指标（可量化）**：
- [ ] 多租户隔离：租户 A 的数据对租户 B 不可见（渗透测试验证）
- [ ] RBAC 权限矩阵覆盖所有 CLI 命令和 API 端点
- [ ] 高可用演练：主节点故障 → 备节点接管 < 10 分钟
- [ ] 合规审计报告可自动生成（CSV / PDF 格式）

**风险评估**:
- 🔴 高风险: 多租户改造涉及数据层深度修改，需要仔细的迁移策略
- 🟡 中风险: SSO 集成依赖外部 IdP 测试环境

**所需资源**: 2 工程师 × 10 周

---

### 里程碑 M7: 自主进化能力（2026 Q4 - 2027 Q1）

**目标**: 实现 SOUL.md 愿景的核心承诺——系统能够自主学习、自动优化、自愈演进。

**功能列表**：
1. **Active-Zero 学习闭环** — 基于任务结果反馈自动调整 IntentClassifier 分类策略
2. **自动 Archetype 提炼** — D-Genesis 分析历史任务模式，自动提炼新 Archetype 原型并提交 RFC
3. **自愈系统增强** — MetabolicWatchdog 升级：检测 → 诊断 → 自动修复三阶段自愈
4. **MEMRL 强化学习** — Memory-Enhanced Reinforcement Learning，Worker 从历史执行中学习最优策略
5. **GeneStitcher 基因缝合** — 优秀 Worker 策略的跨角色基因迁移（`nucleus/Z-Spore/dna/`）
6. **进化报告** — 定期自动生成系统进化报告（性能改进 / 新提炼 Archetype / 学习收益）
7. **Arena 评估框架完善** — `tests/architecture/` B-OS Arena，静态语料库测试 + 历史 Bug 回放
8. **SwarmRLAdapter 设计与实现（M7.X）** — RewardCollector + ExperienceBuffer + EvolutionSignal 三组件架构；奖励函数签名：`reward_fn(rollout: RolloutResult) -> float`，集成至 `organs/D-Execution/swarm_rl/`
9. **TaskResult 质量信号收集（M7.X）** — 成功率 / 延迟 / 用户反馈三维评分，驱动 ExperienceBuffer (state, action, reward, next_state) 元组存储
10. **提示级优化闭环（M7.X）** — Phase 1：无需权重更新的 prompt 进化，通过奖励信号自动筛选高分 Prompt 模板版本
11. **自愈 Worker 机制（M7.X）** — Worker 崩溃后自动重启，从 HoloMemory checkpoint 恢复上下文，Swarm Overwatch 进程负责全局监控与异常检测
12. **垃圾回收 Agent（M7.GC）**（Engineering GC Agent）— 后台定期扫描代码库漂移，自动生成质量评分报告，对可修复漂移自动提交修复 PR

- **M7.GC** 垃圾回收 Agent（Engineering GC Agent）
  - 后台定期（每 24h）扫描代码库，检测与文档/规范不一致的漂移
  - 自动生成质量评分报告（基于 SOUL.md §§ 质量标准）
  - 对可自动修复的漂移自动提交修复 PR（人类 1 分钟内可审合并）
  - 将技术债从「集中爆发式修复」转为「持续小额偿还」
  - 实现位置：`organs/D-Monitoring/organs/gc_agent.py`

**依赖关系**: 依赖 M2（LLM 集成）、M4（联邦数据）、M6（审计基础）

**成功指标（可量化）**：
- [ ] 系统在 30 天运行后，任务成功率相比初始提升 > 10%（通过 Arena 基准对比）
- [ ] Active-Zero 自动生成至少 3 个有效 Archetype（通过 RFC 审查）
- [ ] 自愈系统处理 80% 的 P2 级别故障（无人工介入）
- [ ] MEMRL 在已知任务模式上的 EU 消耗降低 > 20%

**风险评估**:
- 🔴 高风险: LLM 驱动的自主进化存在不可预测性——需要严格的 RFC 审查门控
- 🔴 高风险: 强化学习训练稳定性——需要大量历史数据和仔细的奖励函数设计
- 🟡 中风险: 自动生成的 Archetype 质量参差不齐——需要 `@Devil` 审计角色把关

**所需资源**: 2 工程师 × 12 周（研究 + 实现并行）

---

### 里程碑 M8: 生态规模化（2027 Q1-Q2）

**目标**: 构建自持续的插件生态与开发者社区，实现平台网络效应。

**功能列表**：
1. **插件市场 v2.0** — 付费插件支持（EU 代币结算）、插件评分系统、版本更新推送
2. **公共 Synapse Registry** — 托管公共插件注册中心（synapse.sharedbrain.io 域名计划）
3. **开发者 SDK** — Python SDK (`pip install sharedbrain-sdk`)，封装 BOS-URI API
4. **SaaS 托管版（计划）** — 无需本地部署，一键创建 B-OS 实例
5. **跨系统互联** — 与主流 AI 框架集成（LangChain / CrewAI / AutoGPT 适配器）
6. **国际化** — 多语言 CLI 界面（中文 / 英文 / 日文）

**成功指标（可量化）**：
- [ ] 插件市场 > 50 个可用插件（官方 10 + 社区 40+）
- [ ] SDK PyPI 月下载量 > 1000
- [ ] 月活跃节点数 > 100
- [ ] 社区贡献者 > 50 人

---

## 5. 每个里程碑的详细任务分解

### M1 生产就绪基础设施 — 任务清单

| # | 任务 | 文件路径 | 工时估计 | 优先级 |
|---|------|---------|---------|--------|
| M1.1 | 创建 Dockerfile（多阶段构建）| `deployment/Dockerfile` | 1 天 | P0 |
| M1.2 | 创建 docker-compose.yml | `deployment/docker-compose.yml` | 0.5 天 | P0 |
| M1.3 | 编写 systemd service 文件 | `deployment/sharedbrain-bos.service` | 0.5 天 | P0 |
| M1.4 | 编写 launchd plist 文件 | `deployment/com.sharedbrain.bos.plist` | 0.5 天 | P1 |
| M1.5 | 增强 `/health` 端点（返回组件状态）| `bos_daemon/api.py` | 2 天 | P0 |
| M1.6 | 备份脚本 backup.sh | `bin/ops/backup.sh` | 1 天 | P0 |
| M1.7 | 恢复脚本 restore.sh | `bin/ops/restore.sh` | 1 天 | P1 |
| M1.8 | 完善 .env.template | `config/templates/.env.template` | 0.5 天 | P0 |
| M1.9 | DB 迁移工具 `bos migrate` | `bin/bos_cli/migrate.py` | 3 天 | P1 |
| M1.10 | 容器化集成测试 | `tests/integration/test_docker.py` | 2 天 | P1 |
| M1.11 | 部署文档 | `docs/40-operations/deployment-guide.md` | 1 天 | P1 |

- **M1.14** 结构化日志 Agent 可读性（Structured Logging for Agent Consumption）
  - 所有核心组件日志统一输出为 JSON 格式，携带 `intent_id`、`task_id`、`worker_id`、`component` 字段
  - 支持 LogQL/PromQL 查询（配合 M3 可观测性栈）
  - 基于 `logging_config.py` 的现有 ContextFilter 扩展实现
- **M1.15** `docs/exec-plans/` 版本化执行计划目录
  - 创建 `docs/exec-plans/active/`、`docs/exec-plans/completed/`、`docs/exec-plans/tech-debt-tracker.md`
  - 格式：每个活跃里程碑对应一份 `.md` 执行计划（含进度追踪、阻塞项、决策日志）
  - 参照 Ryan Lopopolo 实践：计划文件同时面向人类审阅和 Agent 解析

### M2 LLM 集成增强 — 任务清单

| # | 任务 | 文件路径 | 工时估计 | 优先级 |
|---|------|---------|---------|--------|
| M2.1 | IntentClassifier LLM 路径实现 | `nucleus/Z-Microkernel/` | 3 天 | P0 |
| M2.2 | Ollama 后端适配器 | `organs/D-Execution/` | 2 天 | P0 |
| M2.3 | `./bos ask` 命令实现 | `bin/bos_cli/ask.py` | 2 天 | P0 |
| M2.4 | 自然语言 → BOS-URI 转换器 | `organs/D-Gateway/` | 3 天 | P0 |
| M2.5 | Worker 结果摘要 LLM 模块 | `organs/D-Execution/` | 2 天 | P1 |
| M2.6 | 意图分类缓存层 | `nucleus/Z-Microkernel/` | 1 天 | P1 |
| M2.7 | LLM 调用失败 Fallback 机制 | `organs/D-Execution/` | 1.5 天 | P0 |
| M2.8 | Prompt 模板版本化系统 | `nucleus/Z-Spore/dna/` | 2 天 | P1 |
| M2.9 | LLM 集成测试套件 | `tests/integration/test_llm.py` | 2 天 | P0 |
| M2.10 | EU 成本追踪（LLM 调用）| `organs/D-Economy/` | 1 天 | P1 |
| M2.11 | 实现 LLMProviderRegistry（支持 Ollama/OpenAI/Anthropic/Google 四提供商统一接口）| `organs/D-Execution/llm_registry.py`（新建）| 3 天 | P0 |
| M2.12 | Streaming 响应支持（所有 LLM 调用统一使用流式输出）| `organs/D-Execution/` | 2 天 | P1 |
| M2.13 | 提供商 A/B 测试框架（可运行时切换，质量对比）| `organs/D-Execution/llm_ab.py`（新建）| 2 天 | P2 |

- **M2.14** SwarmWorker 上下文窗口安全约束
  - `max_iterations` 硬上限（默认 15），超限触发 Fallback Worker
  - 每 5 轮自动记忆压缩（Memory Summarization）：历史轮次压缩为摘要
  - 工具调用链深度 > 8 层时触发 Self-Reflection 自我评估步骤
  - 执行超时（默认 300s）→ 保存中间结果 → 优雅退出
- **M2.15** OODA 执行循环显式化
  - SwarmLifecycleManager 循环中明确标注 Observe/Orient/Decide/Act 四阶段
  - 每阶段写入结构化审计日志，支持循环追踪和调试
  - 循环状态通过 MCP 工具 `get_task_status` 实时可查

### M3 可观测性升级 — 任务清单

| # | 任务 | 文件路径 | 工时估计 | 优先级 |
|---|------|---------|---------|--------|
| M3.1 | Rich TUI 重构 Dashboard | `bin/bos_cli/dashboard.py` | 3 天 | P0 |
| M3.2 | 结构化 JSON Lines 日志系统 | `nucleus/Z-Microkernel/logging.py` | 2 天 | P0 |
| M3.3 | FastAPI Web Server 基础 | `organs/D-Dashboard/server.py`（新建）| 2 天 | P1 |
| M3.4 | htmx 实时任务流页面 | `organs/D-Dashboard/templates/` | 2 天 | P1 |
| M3.5 | WebSocket 任务状态推送 | `organs/D-Dashboard/ws.py` | 1.5 天 | P1 |
| M3.6 | Prometheus `/metrics` 端点 | `bos_daemon/api.py` | 1 天 | P1 |
| M3.7 | EU 趋势 ASCII 图表 | `bin/bos_cli/charts.py` | 1 天 | P2 |
| M3.8 | Webhook 告警集成 | `nucleus/Z-Microkernel/alerting.py` | 1.5 天 | P2 |
| M3.9 | Dashboard 测试 | `tests/e2e/test_dashboard.py` | 1.5 天 | P1 |

---

## 6. 功能优先级矩阵

以下矩阵基于 MoSCoW 方法（Must/Should/Could/Won't）+ 技术复杂度评估：

| 功能 | 用户价值 (1-10) | 技术复杂度 (1-10) | 战略重要性 (1-10) | 优先级 | 里程碑 |
|------|:-----------:|:----------:|:----------:|:------:|:------:|
| Docker 化部署 | 9 | 3 | 10 | 🔴 P0 | M1 |
| 健康检查端点 | 8 | 2 | 9 | 🔴 P0 | M1 |
| 备份自动化 | 8 | 3 | 9 | 🔴 P0 | M1 |
| `./bos ask` 自然语言命令 | 10 | 6 | 10 | 🔴 P0 | M2 |
| IntentClassifier LLM 增强 | 8 | 7 | 9 | 🔴 P0 | M2 |
| Rich TUI Dashboard | 7 | 4 | 7 | 🟠 P1 | M3 |
| 结构化日志系统 | 7 | 3 | 8 | 🟠 P1 | M3 |
| Web Dashboard (FastAPI+htmx) | 7 | 5 | 7 | 🟠 P1 | M3 |
| DB 迁移工具 | 6 | 4 | 8 | 🟠 P1 | M1 |
| Prometheus 指标 | 6 | 2 | 7 | 🟠 P1 | M3 |
| Webhook 告警 | 6 | 3 | 7 | 🟡 P2 | M3 |
| 多节点联邦路由 | 9 | 9 | 10 | 🟠 P1 | M4 |
| 联邦记忆同步 | 8 | 9 | 9 | 🟠 P1 | M4 |
| Worker 结果智能摘要 | 7 | 5 | 7 | 🟡 P2 | M2 |
| 插件标准规范 | 9 | 6 | 10 | 🟠 P1 | M5 |
| 插件 CLI 工具 | 8 | 4 | 9 | 🟠 P1 | M5 |
| 官方插件包 (5个) | 8 | 6 | 8 | 🟡 P2 | M5 |
| RBAC 权限系统 | 7 | 7 | 8 | 🟡 P2 | M6 |
| 多租户支持 | 6 | 8 | 7 | 🟡 P2 | M6 |
| Active-Zero 学习闭环 | 9 | 10 | 10 | 🟢 P3 | M7 |
| 自动 Archetype 提炼 | 8 | 9 | 9 | 🟢 P3 | M7 |
| MEMRL 强化学习 | 7 | 10 | 9 | 🟢 P3 | M7 |
| GeneStitcher 基因缝合 | 6 | 9 | 8 | 🟢 P3 | M7 |
| SSO 集成 | 5 | 6 | 6 | 🟢 P3 | M6 |
| 高可用 Active-Passive | 7 | 8 | 7 | 🟢 P3 | M6 |

---

## 7. 竞品对标时间线

### 当前竞品格局分析

| 系统 | 定位 | 优势 | 劣势 vs B-OS |
|------|------|------|-------------|
| **LangChain** | LLM 应用框架 | 生态庞大、文档完善 | 无自主代谢系统、无 EU 经济、无自愈能力 |
| **CrewAI** | 多 Agent 协作框架 | 易用性高、角色系统清晰 | 无内存持久化、无分布式联邦、无自主进化 |
| **AutoGPT** | 自主 Agent 平台 | 自主任务分解能力强 | 稳定性差、无治理机制、无经济系统 |
| **OpenAI Swarm** | 轻量 Agent 框架 | 官方背书、简洁 | 实验性质、无生产级功能 |
| **Microsoft AutoGen** | 企业多 Agent 框架 | 企业级支持、VS Code 集成 | 依赖度高、无开放插件生态 |

### B-OS 差异化优势时间节点

```
2026 Q1 (当前)
────────────────
✅ 已实现差异化:
  • 7-Chakra 微内核分形架构（独有）
  • EU 能量经济系统（独有）
  • HoloMemory 全息记忆持久化（独有）
  • BOS-URI 全域路由（独有）
  • SOVEREIGN_KEY 身份系统（独有）
  • RFC 治理流程（独有）

2026 Q2
────────────────
⏳ 即将拉开差距:
  • 容器化 + 服务化（追平主流竞品）
  • `./bos ask` 自然语言驱动（领先 CrewAI）
  • 结构化可观测性（超越 AutoGPT）

2026 Q3
────────────────
🚀 建立护城河:
  • 多节点 P2P 联邦（超越所有竞品）
  • Synapse 插件生态（对标 LangChain 生态规模）
  • 跨节点 EU 结算（独有）

2026 Q4
────────────────
🏆 确立领先地位:
  • Active-Zero 自主进化（远超竞品）
  • 企业级 RBAC + 多租户（追平 AutoGen）
  • 自动 Archetype 提炼（独有，无可比拟）

2027 Q1-Q2
────────────────
🌐 生态制胜:
  • Synapse 插件市场（100+ 插件，对标 LangChain Hub）
  • SaaS 托管版（对标 AutoGen Studio）
  • 跨框架适配器（LangChain / CrewAI 互操作）
```

---

## 8. 成功指标体系

### 8.1 技术指标（系统健康）

| 指标 | 当前基线 | Q2 目标 | Q3 目标 | Q4 目标 |
|------|---------|---------|---------|---------|
| 单元测试数量 | 4056+ | 5000+ | 6000+ | 7500+ |
| 集成测试数量 | 15 | 30+ | 50+ | 80+ |
| 测试覆盖率 | 未测量 | > 70% | > 80% | > 85% |
| Daemon 月可用率 | 未正式测量 | > 95% | > 98% | > 99.5% |
| 任务 P50 延迟 | < 500ms (估) | < 200ms | < 150ms | < 100ms |
| 任务 P99 延迟 | < 2s (估) | < 1s | < 800ms | < 500ms |
| Ruff 零错误 | ✅ 持续 | ✅ 持续 | ✅ 持续 | ✅ 持续 |
| AGENTS.md 覆盖率 | 31/31 目录 | 31/31 + 新目录 | 40/40 | 50/50 |

### 8.2 产品指标（用户价值）

| 指标 | 当前基线 | Q2 目标 | Q3 目标 | Q4 目标 |
|------|---------|---------|---------|---------|
| 月活跃节点 (MAN) | 1（开发节点）| 5 | 20 | 100 |
| 月活跃任务数 (MAT) | 内部测试 | > 200/月 | > 1000/月 | > 5000/月 |
| 任务完成率 | > 85% | > 90% | > 93% | > 95% |
| 蜂群平均利用率 | 未测量 | > 40% | > 60% | > 70% |
| 自然语言任务成功率 | N/A (规则引擎) | > 90% (M2 后) | > 93% | > 95% |
| EU 净值增长率 | N/A | 正值 | > +10%/月 | > +20%/月 |

### 8.3 生态指标（社区与平台）

| 指标 | 当前基线 | Q2 目标 | Q3 目标 | Q4 目标 |
|------|---------|---------|---------|---------|
| GitHub Stars | — | 100+ | 500+ | 2000+ |
| GitHub Forks | — | 20+ | 100+ | 300+ |
| 活跃贡献者 | < 5 | 10+ | 25+ | 50+ |
| 官方插件数 | 0 | 0 | 5 | 10 |
| 社区插件数 | 0 | 0 | 3+ | 40+ |
| Discord 成员数 | 0 | 50 | 200 | 1000 |
| 技术博文发布数 | 0 | 3 | 8 | 15 |

### 8.4 指标监控机制

- **每日自动收集**: 技术指标通过 Prometheus + `/metrics` 端点（M3 后）
- **每周人工审查**: 产品指标汇总（`./bos report weekly`，计划命令）
- **每月战略审查**: 生态指标 + 路线图进度 Review，调整优先级

---

## 9. 已知风险与应急预案

### 风险矩阵

| 风险 | 概率 | 影响 | 综合评分 | 应急预案 |
|------|------|------|---------|---------|
| LLM API 成本不可控（M2） | 中 | 高 | 🔴 9 | EU 成本追踪 + 每月预算上限 + Ollama 本地 fallback |
| 分布式一致性 Bug（M4） | 高 | 高 | 🔴 9 | 首期限最终一致性、充分的混沌测试（`tests/chaos/`）|
| 自主进化产生不安全 Archetype（M7） | 中 | 极高 | 🔴 10 | 强制 RFC 门控 + `@Devil` 审计角色必须 review |
| 插件生态安全漏洞（M5） | 中 | 高 | 🔴 9 | 沙箱隔离 + D-Immunity 强制审计 + 插件签名验证 |
| 关键贡献者流失 | 低 | 极高 | 🟡 7 | 文档化 AGENTS.md、录制架构视频教程、扩大核心团队 |
| SQLite 在高并发下的性能瓶颈 | 中 | 中 | 🟡 6 | M1 WAL 优化 + 监控 DB 锁竞争 + 提前规划 PostgreSQL 迁移 |
| LangChain/CrewAI 推出竞争性功能 | 高 | 中 | 🟠 6 | 加速差异化功能（EU 系统、BOS-URI、自主进化）发布 |
| Python 3.13+ 运行时依赖一致性 | 低 | 低 | 🟢 2 | pyproject.toml 固定最低版本，CI 与文档统一到单一运行时基线 |
| SOVEREIGN_KEY 泄露 | 低 | 极高 | 🟠 7 | 密钥轮换机制 + 审计链异常检测 + 立即失效机制 |
| 测试套件维护成本过高 | 中 | 中 | 🟡 6 | 标记慢测试 (`@pytest.mark.slow`)，CI 分层运行策略 |

### 应急响应预案总结

**预案 A — LLM 服务中断**:
```
触发: BOS_LLM_KEY 失效 或 外部 API 不可达
响应: 自动切换 Ollama 本地路径 (BOS_OLLAMA_URL)
      若 Ollama 不可用 → IntentClassifier 降级至规则引擎
      告警通知 @Prime
```

**预案 B — 分布式脑裂**:
```
触发: 多节点联邦检测到网络分区 (M4 后)
响应: 各节点独立运行（优先可用性）
      分区恢复后：基于时间戳的冲突解决（Last Write Wins）
      重要数据冲突提交人工仲裁队列
```

**预案 C — 自主进化越界**:
```
触发: Active-Zero 生成的 Archetype 未通过 @Devil 审计
响应: 自动冻结该 Archetype（隔离至 nucleus/Z-Spore/quarantine/）
      生成事件报告提交 RFC 紧急审查
      不影响已运行 Worker 和任务
```

**预案 D — 数据库大规模损坏**:
```
触发: D-Immunity 检测到多个 DB 文件完整性异常
响应: 立即停止所有写操作（./bos daemon pause）
      启动最近备份恢复流程（bin/ops/restore.sh）
      恢复后运行完整集成测试套件再恢复服务
      预计 RTO: < 2 小时
```

---

## 附录

### A. 里程碑时间线总览

```
2026 Q1 (Jan-Mar)    2026 Q2 (Apr-Jun)    2026 Q3 (Jul-Sep)    2026 Q4 (Oct-Dec)
──────────────────   ──────────────────   ──────────────────   ──────────────────
✅ Foundation Phase (Phase 1-5 完成)         🚧 M1 生产基础设施    🚧 M4 多节点联邦      🚧 M6 企业级功能
  v5.4.1 Beta         🚧 M2 LLM 集成增强   🚧 M5 插件生态       🚧 M7 自主进化
  4056+ 测试          🚧 M3 可观测性升级   Epoch Beta→Gamma      Epoch Gamma
                      v5.5.0 目标          v6.0.0 目标           v7.0.0 目标

2027 Q1 (Jan-Mar)    2027 Q2 (Apr-Jun)
──────────────────   ──────────────────
🚧 M8 生态规模化     🏁 Production Ready
  插件市场 v2.0        SaaS 托管版
  开发者 SDK           Epoch Production
  跨框架适配器
```

### B. 版本里程碑映射

| 版本 | 里程碑 | Epoch | 预计时间 |
|------|--------|-------|---------|
| v5.4.1 | Phase 1-9 完成（Foundation + Consolidation）| Beta | 2026-03-08 ✅ |
| v5.5.0 | Phase 10A（安全基线 + 可观测性 + 治理持久化）| Beta | 2026-04-30 |
| v5.6.0 | Phase 10B（Possession 2.0 + 感知决策桥 + 项目闭环）| Beta | 2026-06-30 |
| v6.0.0 | Phase 10C + M1 分布式基础 | **Gamma** | 2026-09-30 |
| v7.0.0 | M2 + M3 企业级功能 | Gamma | 2026-12-31 |
| v8.0.0 | M4 自主演化 | **Production** | 2027-Q2 |

> **Phase 10 里程碑明细**（见 `docs/exec-plans/Phase-10-Consolidation.md`）：
> M10-1 安全基线 · M10-2 可观测性 · M10-3 治理持久化 · M10-4 Possession 2.0 · M10-5 感知决策管道 · M10-6 项目管理闭环 · M10-7 演化引擎 · M10-8 成熟度 ≥75

### C. 关键技术债务清单

优先于新功能解决的已知技术债务：

| 债务项 | 位置 | 严重性 | 计划解决时间 |
|--------|------|-------|------------|
| `/tmp/` 路径用于持久化数据 | `config/` 默认值 | 🔴 高 | M1（立即）|
| 缺少 DB 迁移版本管理 | 所有 D-Domain DB | 🔴 高 | M1 |
| IntentClassifier 仅规则引擎 | `nucleus/Z-Microkernel/` | 🟠 中 | M2 |
| 日志无结构化格式 | 全系统 | 🟠 中 | M3 |
| 无正式 SLA 定义 | 运营文档 | 🟡 低 | M1 完成后 |
| `tests/unit/D-Genesis/` 收集错误 | `tests/unit/` | 🟠 中 | 立即修复 |
| Context Merging 优化（并发 Swarm Worker 通过共享 HoloMemory 注入跨 Worker 传递上下文，减少重复 Token 消耗）| `organs/D-Execution/`, `nucleus/Z-Spore/` | 🟡 低 | M7 |

---

*本路线图依据 `nucleus/Z-Core/L1-Intent/` 愿景层定义，须经 RFC 流程方可进行重大调整。*  
*下次评审日期: 2026-06-07 (Q2 里程碑完成后)*  
*关联文档: `docs/10-strategy/13-operations-strategy.md` · `docs/10-strategy/10-evolution-roadmap-2026.md`*
