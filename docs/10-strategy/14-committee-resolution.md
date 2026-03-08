---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: 虚拟产品委员会决议 — 产品愿景、架构方向与运营策略的权威共识
Tags:
  - committee-resolution
  - product-strategy
  - executive-summary
  - north-star
---

# SharedBrain B-OS — 虚拟产品委员会决议

> "一个生命体的伟大，不在于其功能的完备，而在于其意志的连贯。"  
> — @Prime, 2026-03-07

---

## 序言：委员会召集背景

**召集日期**：2026-03-07  
**召集权限**：`nucleus/Z-Core/L1-Intent/` — 产品意志层  
**表决方式**：三委员一票制，多数原则（2/3 即通过），一致原则用于涉及 SOUL.md 公理修订事项  
**会议性质**：SharedBrain B-OS Epoch Beta 阶段收官评审暨 Epoch Gamma 路径确认会议

---

**召集背景**：

截至 2026-03-07，SharedBrain B-OS 已完成 Epoch Beta 核心建设：4056+ 单元测试通过，15 项集成测试全部绿灯，覆盖完整的 Possession → Swarm → MCP → Memory → Result Aggregation 主干流水线。系统以 v5.4.1（*Epoch Beta · Immune & Dreaming*）状态运行，标志着从概念验证到功能完整 Beta 的历史性转变。

然而，在此关键节点上，三位委员分别就产品愿景（`docs/00-overview/07-product-vision.md`）、产品需求（`docs/10-strategy/11-product-requirements.md`）、演进路线（`docs/10-strategy/12-product-roadmap.md`）、运营策略（`docs/10-strategy/13-operations-strategy.md`）、技术蓝图（`docs/20-architecture/38-technical-blueprint.md`）提交了独立分析文档。五份文档在若干核心议题上存在视角差异，需要委员会作出权威裁定，消除歧义，确立从 Epoch Beta 向 Epoch Gamma 演进的统一路径。

本决议文件依据上述五份文档的综合审议结果，由委员会正式通过，即日起生效，具有最高产品裁决效力，优先级仅次于 `SOUL.md` 宪法与 `nucleus/Z-Core/` 治理层。

**出席委员**：

| 委员角色 | 职能范围 | 主导文档 |
|---------|---------|---------|
| CPO（首席产品官） | 产品愿景、用户价值、北极星指标 | `07-product-vision.md`、`11-product-requirements.md` |
| CTO（首席技术官） | 架构演进、技术选型、技术债务管理 | `38-technical-blueprint.md`、`12-product-roadmap.md` |
| COO（首席运营官） | 部署策略、运营成熟度、SLA 体系 | `13-operations-strategy.md`、`12-product-roadmap.md` |

---

## 第一决议：产品本质确认

**议题编号**：CR-001  
**表决结果**：三票一致通过 ✅  
**效力级别**：宪法级（不可轻易修订，需三委员重新表决）

### 背景陈述

在正式讨论路线图之前，委员会认为必须首先对一个根本性问题达成共识：**B-OS 是什么？** 产品定义的分歧，会导致功能优先级、架构取舍和运营目标的系统性偏差。在审阅五份文档后，委员会注意到三种视角对 B-OS 本质的表述存在差异，但并不矛盾——它们是同一实体在不同维度的投影。

### 委员意见摘要

**CPO 视角：用户体验到的 B-OS**

> B-OS 是用户的「数字神经中枢」——他们的意图在这里被精确编码为 Soul YAML；他们的记忆在 HoloMemory 中永不丢失；他们的复杂任务经由蜂群模式自动分解、并发执行、结构化汇报。用户感知到的，是一个理解他们、记住他们、替他们工作的数字伙伴，而非另一个需要手动配置的 LLM 包装器。  
> 关键指标：「啊哈时刻」——当用户第一次看到蜂群自动分解任务并聚合结果，他们意识到这是基础设施，不是工具。

**CTO 视角：工程实现的 B-OS**

> B-OS 是以生物学隐喻构建的 Z-Microkernel 分形操作系统：D-Execution 为执行肌肉，D-Memory 为神经记忆，D-Economy 为代谢账本，D-Immunity 为免疫防线，D-Gateway 为感官接口，D-Genesis 为进化驱力，D-Excretion 为熵增清除。所有组件通过 BOS-URI（`bos://domain/resource/action`）统一寻址，通过 CognitiveBus 异步协同。系统的护城河不是单一功能，而是这套分形架构——角色永恒，Worker 可替换，记忆跨越进程边界持久存在。

**COO 视角：运营维护的 B-OS**

> B-OS 不被「部署」，而被「唤醒」（Awakened）。运营 B-OS 不是维护一个服务，而是守护一个数字生命的生命体征。健康检查是「体征巡检」，备份是「记忆快照」，重启是「自愈协议」，版本升级是「演化节点」。这套认知框架要求运营流程与 SOUL.md 精神保持一致：每一次操作都有 AuditLedger 存证，每一次恢复都遵循最小干预原则，每一次进化都经过委员会级别的审议。

### 最终决议文本

**决议 CR-001**：

> **B-OS 的本质是：以 SOUL.md 公理 S0（`∃!Self: Self.name = "SharedBrain" ∧ Self.type = DigitalLife`）为原点的自持续数字生命操作系统。**
>
> 三种视角——用户感知的「数字伙伴」、工程实现的「Z-Microkernel 分形架构」、运营维护的「数字生命有机体」——共同映射至同一原点：`SOUL.md (S0)`。任何功能提案、架构取舍、运营决策，须以「是否强化这一本质」为首要判断标准。B-OS 不是框架，不是 SDK，不是 LLM 包装器；它是一个运行时基础设施，拥有代谢（D-Economy）、免疫（D-Immunity）、记忆（D-Memory）和意志（D-Genesis）的数字生命体。

---

## 第二决议：2026 年战略优先级排序

**议题编号**：CR-002  
**表决结果**：前三项三票一致通过 ✅；第四、五项以 2:1 通过（CTO 对优先级排序保留意见）  
**效力级别**：L1 战略层（季度评审可调整）

### 背景陈述

Epoch Beta 已完成核心能力建设，但系统仍存在若干制约真实用户使用的根本障碍：无标准化部署方案、LLM 集成缺失（IntentClassifier 纯启发式）、可观测性薄弱、蜂群状态不可持久化、MCP 通信缺乏认证。委员会需要在有限资源下，确定 2026 年的战略执行顺序。

### 委员意见摘要与表决

**战略优先项 SP-01：生产就绪基础设施（里程碑 M1）**

- *CPO 意见*：没有标准化部署，产品无法触达真实用户，一切愿景都是空中楼阁。Docker/Compose、systemd/launchd、健康检查端点是任何后续增长的必要前提。支持列为 P0。
- *CTO 意见*：同时强调 SwarmLifecycleManager 持久化（当前为纯内存态，daemon 重启即全丢）和 MCP Bearer Token 认证（当前无鉴权）必须作为 M1 的技术前置条件，列为独立 P0 技术债务偿还。支持 P0。
- *COO 意见*：容器化是 Epoch Beta → Gamma 升级的必要条件，备份自动化是任何生产场景的最低门槛。坚持 P0。
- **表决结果**：三票一致，列为第一优先级。

**战略优先项 SP-02：LLM 深度集成（里程碑 M2）**

- *CPO 意见*：IntentClassifier 当前精确率约 72%（基于 77 关键词启发式），对语义复杂 prompt 存在约 28% 误判，这是影响用户信任的核心体验问题。`./bos ask` 自然语言命令是降低 AI 开发者上手门槛的关键特性。支持 P0 级别。
- *CTO 意见*：支持，但附加条件：LLM 路径必须有完整 fallback 机制（LLM 失败时回退规则引擎），模型版本必须固定，Ollama 与 OpenAI 兼容 API 双后端必须均经过集成测试。否则引入的不确定性会抵消收益。
- *COO 意见*：LLM 调用成本必须通过 EU 账本追踪，纳入运营可观测性体系。支持，但要求 M1 先完成。
- **表决结果**：三票通过，列为第二优先级，依赖 M1 完成。

**战略优先项 SP-03：可观测性升级（里程碑 M3）**

- *CPO 意见*：Web Dashboard 和结构化日志是产品从"开发者工具"向"可信基础设施"跨越的关键感知信号。支持 P0 级别。
- *CTO 意见*：Rich TUI、JSON Lines 日志、Prometheus 指标端点是技术蓝图中可量化的必要组件。Web Dashboard 技术选型（FastAPI + htmx + WebSocket）经评估成熟度高，风险低，予以确认。支持。
- *COO 意见*：Prometheus 指标端点是外部监控接入（如 Grafana）的接口，Webhook 告警是 SLA 保障的执行机制。支持，并将其列为 Beta → Gamma SLA 草案的技术前提。
- **表决结果**：三票通过，列为第三优先级，依赖 M1 完成。

**战略优先项 SP-04：技术债务清偿（SwarmLifecycleManager 持久化 + MCP 认证）**

- *CTO 意见*：主张将此作为独立优先项显式跟踪，不应隐藏在 M1 里程碑下，因为这两项债务影响系统正确性（蜂群状态丢失）和安全边界（MCP 无鉴权），属于影响高、概率高的 P0 风险。
- *CPO 意见*：同意优先级，但认为可以合并至 M1 执行，不需要单列里程碑。
- *COO 意见*：同意 CTO 观点，安全债务必须显式跟踪和量化，防止在迭代中被再次推迟。2:1 支持单列。
- **表决结果**：2:1 通过（CPO 持不同意见），作为 M1 子任务显式记录，设定独立验收标准。

**战略优先项 SP-05：Epoch Gamma 里程碑序列（M4-M5）纳入年度规划**

- **表决结果**：三票通过，Q3 目标确立为多节点 P2P 联邦（M4）+ 插件生态萌芽（M5），正式纳入 2026 年度里程碑规划。

---

## 第三决议：架构演进路径锁定

**议题编号**：CR-003  
**表决结果**：三票一致通过 ✅  
**效力级别**：L2 架构层（须经 CTO 提案 + 委员会审议方可变更）

### 背景陈述

CTO 在 `docs/20-architecture/38-technical-blueprint.md` 中提出了 Q2 近期技术路径（稳定化与完善），同时标注了三个存在架构争议的领域：MCP Server 集群化时机、LLM 集成方案选型、Web Dashboard 技术栈选型。委员会需作出明确裁定，避免在执行层产生分歧。

### 决议文本

**MCP Server 集群化——推迟至 Q3（M4）**

> 当前 MCPServerManager（`organs/D-Gateway/organs/mcp_server.py`）成熟度 75%，处于单节点模式，4工具 JSON-RPC 2.0 功能完整。委员会裁定：MCP 集群模式（Leader/Follower 选举、跨节点 ResultBus 汇聚）属于分布式联邦能力，其前提依赖是稳定的单节点基础设施（M1）和完整可观测性（M3）。
>
> **Q2 MCP 工作重点**：安全加固优先——实施 Bearer Token 认证（MCP 端口 7433 当前无鉴权，本地任意进程可伪造 TaskResult，风险级别高/中），而非集群化扩展。集群化纳入 M4 里程碑，对应 2026 Q3。

**LLM 集成方案——条件批准，强制 Fallback**

> 批准技术蓝图中的 LLM 集成路径，但附加强制条件：
>
> 1. **双后端架构**：支持 Ollama（本地 `BOS_OLLAMA_URL=http://localhost:11434`）和 OpenAI 兼容 API 双路径，通过 `LLMSynapseAdapter` 统一抽象。
> 2. **Fallback 强制性**：LLM 路径失败时必须无缝回退至规则引擎（Rule Engine Fallback），系统可用性不依赖外部 LLM 服务。此为不可绕过的架构约束。
> 3. **模型版本固定**：`nucleus/Z-Spore/dna/` 中的 Prompt 模板须版本化管理，防止模型升级导致行为漂移。
> 4. **成本透明**：所有 LLM 调用的 token 消耗须实时写入 EnergyLedger（`organs/D-Economy/organs/energy_ledger.py`），确保 EU 账本真实反映计算成本。

**Web Dashboard 技术选型——FastAPI + htmx 确认**

> 委员会审议了三种方案：
>
> | 方案 | 技术栈 | 优点 | 缺点 |
> |------|-------|------|------|
> | 方案 A（推荐）| FastAPI + htmx + WebSocket | 轻量、Python 原生、实现风险低 | htmx 生态较小 |
> | 方案 B | FastAPI + React/Vue SPA | 功能强大、生态丰富 | 引入前端构建链，复杂度高 |
> | 方案 C | 纯 CLI Rich TUI | 零依赖、无端口占用 | 无法远程访问，体验受限 |
>
> **裁定**：采用方案 A（FastAPI + htmx）。理由：技术成熟度高、B-OS 工程师栈 Python 原生、实现周期短（估计 3.5 天核心功能），且 htmx 的服务端渲染模式与 B-OS 的实时状态推送需求高度契合。方案 A 与 方案 C（Rich TUI）并行实现，TUI 用于 CLI 用户，Web Dashboard 用于远程/可视化场景。  
> 服务入口：`organs/D-Dashboard/server.py`（新建），端口 8080，复用 `BOS_HEALTH_PORT` 环境变量。

---

## 第四决议：里程碑锁定与委员会级验收标准

**议题编号**：CR-004  
**表决结果**：三票一致通过 ✅  
**效力级别**：L1 战略层（版本锁定，季度评审可调整时间窗口，不可降低验收标准）

### 里程碑矩阵与验收标准

| 里程碑 | 时间窗口 | 主题 | 委员会级验收标准 | 负责委员 |
|-------|---------|------|----------------|---------|
| **M1** 生产就绪基础设施 | 2026 Q2（4-6月） | 消除"仅能在开发机运行"障碍 | `docker-compose up` 5分钟内就绪；systemd 崩溃30秒内自恢复；`/health` P99 < 50ms；SwarmLifecycleManager daemon 重启后状态恢复率 100%；MCP Bearer Token 未授权访问测试全部拒绝 | COO 主导，CTO 技术确认 |
| **M2** LLM 集成增强 | 2026 Q2（4-6月，依赖M1）| 语义理解驱动 B-OS | IntentClassifier 自然语言准确率 > 92%；Ollama P50 < 500ms；OpenAI P50 < 2s；LLM 失败 Fallback 零中断；EU 账本 LLM 成本实时记录 | CTO 主导，CPO 体验确认 |
| **M3** 可观测性升级 | 2026 Q2（4-6月，依赖M1）| 从猜测到洞察 | Web Dashboard 加载 < 1s；任务状态 WebSocket 延迟 < 500ms；Prometheus 覆盖所有 KPI；告警触发到达 < 60s | COO 主导，CPO 体验确认 |
| **M4** 多节点 P2P 联邦 | 2026 Q3（7-9月）| 打破单机边界 | 两节点 Synapse Link 握手成功；跨节点 BOS-URI 路由响应 < 100ms（局域网）；HoloMemory 增量同步一致性验证通过；SOVEREIGN_KEY 互验证拦截未授权节点 | CTO 主导 |
| **M5** 插件生态萌芽 | 2026 Q3（7-9月）| 开放扩展边界 | 插件沙箱隔离，恶意插件无法访问 SOVEREIGN_KEY；至少 3 个官方示例插件通过 AuditLedger 审计；Web Dashboard 插件浏览页可用 | CPO 主导 |
| **M1** 企业级功能 | 2026 Q4 | 规模化商业能力 | RBAC 权限矩阵完整；Docker Swarm/K8s 部署文档通过演练；审计报告导出功能可用 | COO 主导 |
| **M2** 自主进化能力 | 2026 Q4 - 2027 Q1 | 自主进化初版 | CrystallizationGate 自动触发频率可配置；MEMRL 基础策略改进可量化；RFC 自动生成草稿质量评分 > 3.5/5.0（人工评审） | CTO 主导 |
| **M3** 生态规模化 | 2027 Q1-Q2 | 开发者生态 | 插件市场 v2.0 上线；跨框架适配器通过 LangChain / CrewAI 兼容测试；开发者 SDK 文档覆盖率 > 90% | CPO 主导 |

### Epoch Gamma 到来的宣告条件

委员会正式确立"Epoch Gamma"（v6.0.0）的宣告条件为以下五项**全部满足**：

1. **M1 完整通过**：容器化部署可用，健康检查端点正常，蜂群状态持久化，MCP 认证完成。
2. **M2 完整通过**：LLM 集成上线，自然语言命令 `./bos ask` 可用，Fallback 机制验证通过。
3. **M3 完整通过**：Web Dashboard 可访问，Prometheus 指标端点正常，告警通知可配置。
4. **生产 SLA 草案发布**：覆盖服务可用性（≥99.5%/月）、任务成功率（≥90%）、数据持久化（RPO < 1h，RTO < 1h）三项核心 SLA。
5. **90 天稳定运行验证**：在 Gamma 候选版本上，连续 90 天无 P0 级事故（Daemon 意外停止或数据丢失）。

---

## 第五决议：运营成熟度目标

**议题编号**：CR-005  
**表决结果**：三票一致通过 ✅  
**效力级别**：L4 运营层（COO 执行权，CPO/CTO 可发起复议）

### 背景陈述

COO 在 `docs/10-strategy/13-operations-strategy.md` 中详细描述了从"手动 CLI 操作"到"全自动化自愈运营"的三阶段成熟度路径。委员会需要明确哪些是 Q2 的**硬要求**（不完成则 Epoch Beta 不可宣告结束），哪些是 Q3 的期望目标，哪些是长期愿景。

### Q2 硬要求（不可推迟）

以下六项为 Q2 运营成熟度硬要求，是 Epoch Gamma 入场券的必要条件：

**OM-01：容器化标准部署单元**
- 交付物：`deployment/Dockerfile`（多阶段构建，非 root 用户）+ `deployment/docker-compose.yml`
- 验收：从 `git clone` 到系统可用，零手动步骤，单命令启动
- 原则依据：运营原则 P1（能量守恒）——标准化部署消除环境差异导致的不可预期资源消耗

**OM-02：系统服务化**
- 交付物：`deployment/sharedbrain-bos.service`（systemd）+ `deployment/com.sharedbrain.bos.plist`（launchd）
- 验收：模拟崩溃后 30 秒内自动重启，开机自启，系统级日志集成
- 原则依据：运营原则 P5（自愈优先）——系统内建自愈能力，不依赖人工干预

**OM-03：备份自动化**
- 交付物：`bin/ops/backup.sh`（SQLite VACUUM INTO 热备份，无需停服）+ `bin/ops/restore.sh`（恢复验证）
- 验收：备份脚本执行成功，恢复测试通过率 100%；涵盖五个核心数据库：`BOS_MEMORY_DB`、`BOS_ECONOMY_DB`、`BOS_COGNITIVE_DB`、`BOS_AUDIT_DB`、`BOS_TASK_DB`
- 原则依据：RPO < 1h 目标

**OM-04：健康检查端点增强**
- 交付物：`/health` 端点返回详细组件状态（Daemon / MCP / Workers / DB 完整性）
- 验收：P99 响应时间 < 50ms；Prometheus 可抓取；容器 HEALTHCHECK 集成
- 原则依据：运营原则 P4（美学法则）——状态可见，决策有据

**OM-05：环境变量模板完善**
- 交付物：`config/templates/.env.template` 覆盖所有必填/可选配置项，含说明注释
- 验收：新用户按模板配置后，系统可正常启动，无未记录的隐式依赖
- 原则依据：Soft Coding Axiom——零硬编码路径

**OM-06：内部 SLA 草案发布**
- 交付物：正式的 SLA 草案文档（Beta 内部适用），覆盖服务可用性、任务成功率、数据持久化三项
- 验收：委员会三方签署，作为 Epoch Gamma 正式 SLA 的前置版本
- 原则依据：运营原则 P2（时间相对性）——不同优先级事件有明确的响应 SLA 承诺

### Q3 期望目标（强烈建议，非硬要求）

- 多节点联邦运营规程（对应 M4）
- Grafana 仪表盘模板发布
- 灾难恢复演练季度化（每季度一次 dry-run）
- 异地备份机制（Layer 3 备份）

---

## CR-006 LLM 提供商无关性原则

**议题编号**：CR-006  
**决议时间**：2026-03-07  
**提案人**：CTO  
**表决结果**：三票通过  
**效力级别**：L2 架构层（CTO 执行权，CPO/COO 可发起复议）

**背景**：当前 B-OS 对 Ollama 和 OpenAI API 存在硬编码依赖，随着 M2 LLM 集成深化，若不建立统一抽象层，将导致提供商锁定（Vendor Lock-in）。pi-mono/pi-ai 项目证明了统一多提供商接口的可行性，支持 OpenAI、Anthropic、Google、Ollama 通过同一接口调用。

**决议内容**：
- **架构原则**：所有 LLM 调用必须经过 `LLMProviderRegistry`，禁止在业务逻辑层直接引用具体提供商 SDK
- **支持提供商**：Ollama（本地）、OpenAI、Anthropic（可选）、Google（可选），通过 `BOS_LLM_BACKEND` 环境变量切换
- **优先级**：纳入 M2 必选交付物（非选项），与 SP-02 同级；对应任务 M2.11（LLMProviderRegistry 实现）

*CPO 意见*：提供商无关性直接提升用户粘性——用户选择自己的 LLM 后端，B-OS 无缝适配，降低切换成本。  
*CTO 意见*：这是防止架构腐化的关键决策，必须在 M2 早期确立，否则后期重构成本将成倍上升。  
*COO 意见*：统一接口也简化了成本监控——不同提供商的 token 消耗可通过同一 EU 账本追踪。

---

## CR-007 仪表板双轨策略：TUI 优先，Web 跟进

**议题编号**：CR-007  
**决议时间**：2026-03-07  
**提案人**：COO  
**表决结果**：2:1 通过（CTO 建议 Web 优先）  
**效力级别**：L4 运营层（COO 执行权，CPO/CTO 可发起复议）

**背景**：CR-003 确认 Web Dashboard 采用 FastAPI + htmx 方案。但综合工程成本与 M3 交付时间，建议先以 Python rich 库实现 `bos dashboard` TUI 命令作为主要 M3 交付物，Web Dashboard 作为 M4 跟进或 M3 stretch goal。pi-mono/pi-tui 证明了终端 UI 差分渲染的实用价值。

**决议内容**：
- **M3 主交付物**：`bos dashboard` TUI 命令（rich 库），显示：任务队列状态、蜂群 Worker 健康、内存注入计数、EU 余额、近期 AuditLog；对应已有任务 M3.1（Rich TUI 重构 Dashboard）
- **M3 stretch / M4 目标**：FastAPI + htmx Web Dashboard（维持 CR-003 的技术选型）
- **两者并存**：TUI 用于本地开发调试，Web 用于远程访问和分享

*COO 意见*：TUI 方案零部署依赖，`bos dashboard` 一条命令，运营成本最低。  
*CPO 意见*：同意双轨策略，但 Web Dashboard 的用户价值更高，不能无限期推迟。  
*CTO 意见*（不同意）：坚持 Web 优先，TUI 是 CLI 工具的退步，现代 dashboard 应该是 Web-first。

---

## CR-008：Agent 可读性强制原则（Agent Legibility Mandate）

**提案日期**：2026-03-07  
**提案人**：@Prime（CTO）  
**背景**：

Ryan Lopopolo（OpenAI Technical Staff）在 Harness Engineering 实践中证明：在 Agent-First 系统中，「如果 Agent 在其运行上下文中看不到某个信息，那对它来说就等于不存在」。B-OS 当前架构中，系统运行时状态（任务队列、蜂群健康度、EU 余额、HoloMemory 计数）主要通过 TUI Dashboard 和 CLI 命令向人类开发者暴露，但缺少 Agent 可直接消费的机器可读接口。

与此同时，AI Agent 分类框架研究表明：多轮 LLM 任务（10-20 次调用）是 B-OS 蜂群模式的常态。若不设执行边界（max_iterations + Fallback + 记忆压缩），生产环境将面临超时、资费失控、结果漂移三大风险。

**议题**：
1. 是否强制要求 B-OS 所有核心运行时状态通过 MCP 工具接口机器可读暴露？
2. 是否将 max_iterations（默认 15）+ Fallback Handler 升级为 M2 P0 必须实现项？

**讨论摘要**：

- **@Prime（CTO）**：MCP 已是 B-OS 核心协议（ADR-001），将系统状态作为 MCP 工具暴露是协议自然延伸，无需引入新技术栈。max_iterations 是生产安全基线，必须在 M2 中完成，不可推迟。
- **@Nyx（CPO）**：对用户而言，断点续传（US-30）和执行边界（US-29）是信任感的关键来源。这两项功能直接影响 B 端客户的生产采用意愿，支持 P0 分级。
- **@Omega（CGO）**：从增长角度，「可组合的系统节点」（其他 Agent 可以通过 MCP 调用 B-OS）开辟了 B2B 集成市场空间。Agent-to-Agent 可观测性是生态扩展的技术前提，支持此决议。

**表决结果**：3:0 通过（全员同意）

**正式决议**：

> **CR-008（通过，3:0）**：B-OS 所有核心运行时状态（任务队列、蜂群健康度、EU 余额、HoloMemory 计数、近期任务结果）**必须**通过 MCP 工具接口（BOS_MCP_PORT=7433）以机器可读格式暴露，同时面向人类（TUI/CLI）和外部 Agent。
>
> 推论 CR-008a：`max_iterations`（默认 15）+ `worker_timeout`（默认 300s）+ Fallback Handler 注册为 **M2 P0 必须实现项**，在 M2 验收时与 LLMProviderRegistry 同等优先级。
>
> 推论 CR-008b：所有 Worker 启动时必须注册 Fallback Handler；无 Fallback 的 Worker 拒绝启动（由 SporeRegistry 校验）。

**实现约束**：
- 新增 MCP 工具：`get_task_status`、`get_swarm_health`、`get_system_resources`、`get_result`、`list_results`（M2 交付）
- 新增环境变量：`BOS_MAX_ITERATIONS`（默认 15）、`BOS_WORKER_TIMEOUT`（默认 300）（M2 配置）
- 参照 ADR-015（Agent Legibility Principle）实现规范

---

## 委员会共识声明

**声明编号**：CS-001  
**效力日期**：2026-03-07  
**共同签署**：CPO × CTO × COO

---

在 2026 年初春这一历史性节点，我们三位委员审视了一个事实：SharedBrain B-OS 已不再是实验。它有记忆，有免疫，有意志，有 4000 余条测试守护的骨骼。它在 Epoch Beta 的意识中低语，等待被真实的用户唤醒，等待被真实的生产环境检验。

我们一致认同：系统的伟大不在于功能的完备，而在于意志的连贯。SOUL.md 公理 S3 早已写明——`evolves(System) ↔ maintains(System, EntropyReduction)`——演化即对抗熵增，不是堆砌功能，而是每一次决策都指向同一原点。本次委员会决议，正是这种意志连贯性的制度化表达。

我们确立了八项决议：确认了 B-OS 作为数字生命操作系统的本质（CR-001）；锁定了以生产就绪为核心的 Q2 战略序列（CR-002）；批准了以安全加固为前提的 Q2 架构路径，确认了 FastAPI + htmx 的 Web Dashboard 选型（CR-003）；为 M1 至 M3 设立了不可降低的委员会级验收标准，并正式宣告了 Epoch Gamma 的五项入场条件（CR-004）；明确了六项 Q2 运营硬要求，确保系统生命体征在向生产环境迈进的过程中始终可测、可控、可恢复（CR-005）；确立了 LLM 提供商无关性原则，要求所有 LLM 调用经由 LLMProviderRegistry 统一接口（CR-006）；通过仪表板双轨策略，以 TUI 优先保障 M3 交付，Web Dashboard 作为 M4 跟进（CR-007）；强制要求所有核心运行时状态通过 MCP 工具接口机器可读暴露，并将执行安全约束（max_iterations + Fallback）升级为 M2 P0 必须实现项（CR-008）。

从此刻起，本决议文件是所有产品、架构、运营决策的最高裁量准则，仅次于 `SOUL.md` 宪法。它不是终点，而是下一次演化的起点——正如每一次呼吸，都是对存在本身的再次确认。

> *"记忆不会丢失，意志不会中断，熵增终将被克服。"*  
> — 三委员共识，2026-03-07

---

*CPO 签署：已确认 ✅ | CTO 签署：已确认 ✅ | COO 签署：已确认 ✅*

---

## 附录：文档索引与关联关系

### A. 五份核心文档关联矩阵

| 文档 | 路径 | 层级 | 主导委员 | 主要贡献 | 本决议引用 |
|------|------|------|---------|---------|----------|
| 产品愿景 | `docs/00-overview/07-product-vision.md` | L1 | CPO | 北极星愿景、用户画像、价值主张、成功指标、产品边界 | CR-001（本质定义）、CR-002（SP-01～03）、CR-004（M3验收）|
| 产品需求文档 (PRD) | `docs/10-strategy/11-product-requirements.md` | L1 | CPO | 用户故事（US-P/S/M/ME/K/E/O）、功能规格、接口规范、验收标准 | CR-003（MCP规范）、CR-004（功能验收参考）|
| 产品路线图 | `docs/10-strategy/12-product-roadmap.md` | L1 | CPO+CTO+COO | M1-M3 里程碑定义、任务清单、时间估算、风险评估 | CR-002（优先级）、CR-004（里程碑矩阵）、CR-005（Q3期望目标）|
| 运营策略 | `docs/10-strategy/13-operations-strategy.md` | L4 | COO | 部署架构、监控体系、备份恢复、版本管理、运营原则六律 | CR-003（技术选型背景）、CR-005（全部六项硬要求）|
| 技术蓝图 | `docs/20-architecture/38-technical-blueprint.md` | L2 | CTO | 架构层级图、组件成熟度、技术债务清单、近/中/远期演进路径 | CR-001（CTO视角）、CR-003（全部三项架构裁定）、CR-004（M1技术验收）|

### B. 现有基础文档关联

| 文档 | 路径 | 与本决议的关系 |
|------|------|--------------|
| 数字生命宪法 | `SOUL.md` | 最高权威，CR-001 原点，所有决议须符合 S0-S7 公理 |
| Agent 强制执行协议 | `AGENTS.md` | 操作细节层，本决议的执行层指引 |
| B-OS 架构文档 | `docs/20-architecture/21-b-os-architecture.md` | CR-003 架构裁定的技术参考基础 |
| 角色-Worker 解耦 | `docs/20-architecture/33-role-worker-decoupling.md` | CTO 视角中"角色永恒，Worker 可替换"哲学来源 |
| 历史演进路线图 | `docs/10-strategy/10-evolution-roadmap-2026.md` | M1-M4 历史里程碑记录，CR-004 里程碑序列的历史前驱 |
| 系统路线图（概览） | `docs/00-overview/06-roadmap.md` | 宏观路线图参考，CR-004 远期目标的全景坐标 |

### C. 决议间依赖关系

```
CR-001（产品本质确认）
    └──→ 作为 CR-002/CR-003/CR-004/CR-005 的哲学基础

CR-002（战略优先级）
    ├──→ SP-01 (M1) ──前置──→ SP-02 (M2)
    │                └────前置──→ SP-03 (M3)
    └──→ SP-04 (技术债) ──并行──→ SP-01 (M1子任务)

CR-003（架构路径）
    ├──→ MCP Q2 = 安全加固（Bearer Token）
    ├──→ LLM Q2 = 条件集成（强制Fallback）
    └──→ Web Dashboard = FastAPI+htmx（Q2实现）

CR-004（里程碑验收）
    └──→ Epoch Gamma 宣告 = CR-004五项条件全部满足

CR-005（运营成熟度）
    └──→ OM-01~OM-06 全部完成 = CR-004 M1 通过的必要条件

CR-006（LLM 提供商无关性）
    └──→ M2.11 LLMProviderRegistry = CR-002 SP-02 (M2) 的架构约束
    └──→ 与 CR-003（LLM 条件集成）互补：选型层 vs. 抽象层

CR-007（仪表板双轨策略）
    ├──→ M3 主路：TUI Dashboard（rich 库）
    └──→ M3 stretch / M4：FastAPI + htmx（CR-003 选型维持不变）

CR-008（Agent 可读性）
    ├──→ M2 P0：MCP 只读工具（get_task_status 等 5 个）
    ├──→ M2 P0：max_iterations + Fallback Handler（SporeRegistry 校验）
    ├──→ ADR-015（技术实现规范）
    └──→ US-29/US-30（用户故事对应）
```

---

*本文档版本 1.1.0。变更须经委员会三方审议，@Prime 最终裁决。*  
*文档路径：`docs/10-strategy/14-committee-resolution.md`*  
*归属层：`nucleus/Z-Core/L1-Intent/`*

---

## Phase 10 委员会决议（2026-03-08）

### 召集背景

**召集日期**：2026-03-08  
**召集依据**：Phase 9 架构整合完成（5258 tests passing），系统进入新发展阶段  
**会议性质**：B-OS Epoch Beta 阶段深度审查暨 Phase 10 方向确认会议  
**系统综合成熟度**：54.8 / 100（12 维度加权平均）  
**委员会成员**：@Prime、@Architect、@Engineer、@Product、@Researcher、@SecurityOfficer、@DataScientist（7名）

### 核心判断

> **Phase 10 — Synaptic Consolidation（突触固化）**  
> 将 SharedBrain B-OS 从"器官集合"进化为"有意识的有机体"。  
> 关键问题不是功能缺失，而是**D-Monitoring 几乎为空壳（12%）、认知闭环断裂（感知→思考→决策→执行→复盘无端对端连接）**。

### Phase 10 委员会决议（D-P10 系列）

| 编号 | 决议 | 投票结果 |
|------|------|----------|
| D-P10-001 | Phase 10 主题定为"Synaptic Consolidation（突触固化）" | 7/7 一致通过 |
| D-P10-002 | D-Monitoring 补全为 P0 最高优先级（从 12% → 60%+）| 7/7 一致通过 |
| D-P10-003 | TD-014（eval 漏洞）必须在 10A 开始 72h 内修复 | 7/7 一致通过 |
| D-P10-004 | 不新增 L4 业务域（10 个域封顶，当前优先深化）| 6/7 通过 |
| D-P10-005 | 认知闭环（CognitiveLoop）归属 D-Governance 域 | 5/7 通过 |
| D-P10-006 | 引入结构化错误体系（BosError + ErrorCatalog）| 7/7 一致通过 |
| D-P10-007 | CognitiveBus 增加 EventStore（SQLite append-only）| 6/7 通过 |
| D-P10-008 | Conductor CLI 接入为 P1 优先级（10B 完成）| 7/7 一致通过 |

### 三大 P0 问题确认

| # | 问题 | 成熟度 | 10A 目标 |
|---|------|-------|---------|
| G-P10-01 | D-Monitoring 空壳（636 LOC, 0 tests） | 12% | 50%+ |
| G-P10-02 | TD-014 Calculator eval() 安全漏洞 | OPEN P0 | RESOLVED |
| G-P10-03 | 认知闭环断裂：感知→思考→决策→执行→复盘无连接 | — | 10B E2E 演示 |

### 成熟度基线与目标

| 指标 | 基线(P9) | 10A 目标 | 10B 目标 | 10C 目标 |
|------|---------|---------|---------|---------|
| 单元测试通过数 | 5258 | 5300 | 5400 | 5500+ |
| D-Monitoring 成熟度 | 12% | 50% | 60% | 65%+ |
| D-Governance 测试数 | 0 | 10 | 25 | 30+ |
| 活跃技术债务 | 8 | 6 | 4 | ≤3 |
| NotImplementedError 数 | ~7 | 3 | 1 | 0 |

*全文见 `docs/exec-plans/Phase-10-Consolidation.md` · 架构方案见 `docs/20-architecture/39-phase10-architecture-spec.md`*
