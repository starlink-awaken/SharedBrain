---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Created: 2026-03-07
Summary: SharedBrain B-OS 产品路线图 2026-2027
---

# SharedBrain B-OS — 产品路线图 (Product Roadmap 2026-2027)

> **版本**: B-OS v5.5.0 (Epoch Omega · Federated Sovereignty)  
> **参考文件**: `docs/00-overview/06-roadmap.md` · `docs/10-strategy/10-evolution-roadmap-2026.md` · `SOUL.md`  
> **更新日期**: 2026-03-07  
> **治理归属**: `nucleus/Z-Core/L1-Intent/` (愿景层)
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
