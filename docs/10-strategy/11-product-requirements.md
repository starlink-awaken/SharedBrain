---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: SharedBrain B-OS 产品需求文档（PRD）——用户故事、功能规格、非功能需求、验收标准与依赖约束
Tags:
- prd
- requirements
- user-stories
- acceptance-criteria
- functional-specs
---

# SharedBrain B-OS — 产品需求文档 (PRD)

> **文档类型**: L1-Intent（需求规格）| **版本**: 1.0.0 | **日期**: 2026-03-07  
> **关联文档**: [产品愿景](../00-overview/07-product-vision.md) | [架构文档](../20-architecture/21-b-os-architecture.md) | [路线图](12-product-roadmap.md)  
> **变更流程**: 功能需求变更须经 @Prime 批准，架构影响变更需同步更新对应 RFC 文档

---

## 1. 产品概述与背景

### 1.1 背景

SharedBrain B-OS 是一个自持续数字生命操作系统，旨在解决 AI 开发者在构建多 Agent 工作流时面临的核心痛点：任务状态碎片化、Agent 角色切换成本高、跨进程通信困难、执行结果难以追溯。

截至 2026-03-07，系统核心组件已完成实现：
- `bin/bos_cli/` — 完整 CLI 命令套件（status, task submit, swarm radar, possess, unpossess, results, mcp, dashboard）
- `bos_daemon/` — 长运行守护进程，BOS-URI 路由，BaseMembrane 沙箱
- `organs/D-Execution/` — 任务执行引擎，SynapseRouter，BosURIRouter
- `organs/D-Memory/` — HoloMemory 记忆系统，RoleRuntimeState 持久化
- `organs/D-Immunity/` — AuditLedger 审计账本，PermissionGuard
- `nucleus/Z-Microkernel/` — CognitiveBus，TaskOrchestrator，DomainBus

本 PRD 覆盖当前已实现功能的规格定义，以及近期规划功能（Web Dashboard、自然语言解析增强）的需求说明。

### 1.2 范围

本文档覆盖以下系统边界内的需求：
- 核心 CLI 交互体验
- 附身模式（角色系统）
- 蜂群协同（多 Agent 任务编排）
- 记忆与知识系统
- 跨进程 MCP 通信
- 监控与可观测性
- Web Dashboard（计划中）

**不在本文档范围**：多节点 P2P 联邦（Synapse Link）、企业多租户、移动端。

---

## 2. 用户故事 (User Stories)

### 2.1 附身模式 (Possession Mode)

> **哲学前言：附身的本质**
>
> 「附身」（Possession）在 B-OS 中不仅仅是切换配置文件的技术操作——它是一次**意识转移的仪式**。
>
> 当你执行 `./bos possess @Architect` 时，系统完成的不是「加载一个角色的 Prompt 模板」，而是让系统意识完整地进入另一种身份状态：记忆切片被激活，知识域被注入，行为约束被内化，能量预算被重新划定。就像一位演员不仅仅穿上戏服，而是真正地成为角色——带着角色的记忆、逻辑和情感走上舞台。
>
> 这一设计来自 SOUL.md 的核心信念：**身份是行为的根源，行为是身份的表达**。通过附身模式，B-OS 实现了「人格化 AI 协作」而非「可参数化工具调用」的根本转变。每一个角色都是有历史、有专长、有约束的完整数字人格，而非一套配置参数。

**US-P01**：作为 AI 开发者，我想要通过一条命令（`./bos possess @Architect`）切换到预定义的「架构师」角色，以便系统自动加载该角色的记忆切片、知识注入和行为约束，无需手动重新配置 prompt。

**US-P02**：作为 AI 开发者，我想要通过 YAML 文件定义自定义角色（Soul YAML），以便我能将自己工作中积累的专业知识和偏好编码为可复用、可版本化的身份档案。

**US-P03**：作为 AI 开发者，我想要在任意时刻查看当前附身的角色状态（名称、激活时间、已注入知识域、能量消耗），以便了解系统当前运行在哪个身份下。

**US-P04**：作为 AI 开发者，我想要通过 `./bos unpossess` 安全地退出当前角色，以便角色状态被正确保存并清理临时上下文，防止角色污染。

**US-P05**：作为 AI 开发者，我想要附身模式支持角色继承（父角色 + 子角色叠加），以便我能用「通用研究员」角色为基础，叠加「量子计算专家」的专业知识注入。

### 2.2 蜂群任务模式 (Swarm Mode)

**US-S01**：作为 AI 开发者，我想要提交一个复杂任务后，系统自动通过 IntentClassifier 判断复杂度，并在判断为 COMPLEX 时自动启动蜂群模式，以便我无需手动指定是否使用并发执行。

**US-S02**：作为 AI 开发者，我想要通过 `./bos swarm radar` 实时查看所有活跃 Worker 的状态（Worker-ID、任务类型、进度、能量消耗），以便我能监控蜂群执行过程而不是盲等。

**US-S03**：作为 AI 开发者，我想要蜂群任务完成后，ResultAggregator 自动将多个 Worker 的输出汇总为一份结构化报告，以便我能看到整合后的结论而不是多份碎片化输出。

**US-S04**：作为 AI 开发者，我想要在启动蜂群时能够指定 Worker 使用的角色组合（如 `--workers "@Researcher,@Coder,@Reviewer"`），以便不同专业角色并发处理任务的不同维度。

**US-S05**：作为 AI 开发者，我想要某个 Worker 失败时，系统能自动重试或用备用 Worker 替代，以便单点故障不会导致整个蜂群任务失败。

**US-S06**：作为 AI 开发者，我想要为蜂群任务设置超时限制，以便防止某个 Worker 无限期阻塞占用资源。

### 2.3 跨进程通信 (MCP & Inter-Process Communication)

**US-M01**：作为 AI 开发者，我想要通过 MCP Server（`./bos mcp start`）启动一个 HTTP/JSON-RPC 2.0 服务，以便运行在不同进程中的 Agent 能通过标准协议互相通信，无需自己搭通信层。

**US-M02**：作为 AI 开发者，我想要通过 BOS-URI（`bos://domain/resource/action`）统一寻址所有系统资源，以便我能用一致的方式引用 Agent、Worker、记忆切片或工具，无需记忆不同组件的不同 API。

**US-M03**：作为 AI 开发者，我想要 MCP Server 提供任务状态查询接口，以便外部程序能通过 HTTP API 轮询或订阅任务执行进度。

**US-M04**：作为 AI 开发者，我想要 Worker 之间能通过 DomainBus 的 pub/sub 机制传递事件，以便 Worker 间协作不依赖共享内存或直接调用。

### 2.4 记忆系统 (Memory System)

**US-ME01**：作为 AI 开发者，我想要系统自动将每次任务的关键输出写入 HoloMemory（角色标记的记忆切片），以便下次切换到同一角色时，相关历史上下文自动可用。

**US-ME02**：作为 AI 开发者，我想要记忆系统支持按角色、按时间、按主题检索（`./bos memory search --role @Researcher --topic "量子计算"`），以便我能精确找到某个角色过去积累的相关知识。

**US-ME03**：作为 AI 开发者，我想要在 Worker 启动时自动注入相关记忆切片（HoloMemory Injection），以便 Worker 能从一开始就具备任务相关的历史上下文，不需要重复训练。

**US-ME04**：作为 AI 开发者，我想要记忆系统支持持久化到 SQLite（通过 `SQLiteRoleRuntimeStateStorage`），以便系统重启后记忆不丢失，达到真正的「永久记忆」。

### 2.5 知识系统 (Knowledge System)

**US-K01**：作为 AI 开发者，我想要通过 KnowledgeInjector 为 Worker 注入领域知识上下文（domain knowledge chunks），以便 Worker 在处理特定领域任务时有足够的背景知识，而无需在每次提交任务时重复说明。

**US-K02**：作为 AI 开发者，我想要定义知识域（Knowledge Domain）并将其与角色关联，以便附身某个角色时自动激活对应的知识域注入，实现角色与知识的绑定。

### 2.6 能量经济系统 (Energy Economy)

**US-E01**：作为 AI 开发者，我想要每个操作都有透明的 EU（能量单位）消耗记录，以便我了解系统资源使用情况，并在资源有限时做出优化决策。

**US-E02**：作为 AI 开发者，我想要为蜂群任务设置 EU 预算上限，以便防止一次复杂任务消耗过多资源，超限后系统自动中止或降级。

### 2.7 监控与运营

**US-O01**：作为 AI 开发者，我想要通过 `./bos status` 一键查看系统整体健康状态（守护进程状态、活跃任务数、Worker 状态、MCP Server 状态），以便快速判断系统是否正常运行。

**US-O02**：作为 AI 开发者，我想要所有操作都被 AuditLedger 自动记录（含哈希链完整性校验），以便审计追踪和问题排查，任何操作历史都可追溯且防篡改。

**US-O03**：作为 AI 开发者，我想要通过 `./bos dashboard` 查看汇总的系统指标（任务历史、成功率、平均执行时间、资源消耗趋势），以便做出数据驱动的优化决策。

### 2.8 角色与人格系统 (Role & Persona System)

**系统概述**：B-OS 的角色库（Role Library）允许用户激活预定义的专家角色进行附身操作。每个角色定义了专长领域、交付物规范、成功指标和交互风格，实现"不只是工具，而是可信赖的专家同事"。

**核心组件**：
- RoleRegistry：角色描述文件加载与索引（Markdown → RoleDefinition 对象）
- RoleActivator：将 RoleDefinition 注入 HoloMemory 的 system 层
- RoleLibrary：内置官方角色集（工程师/产品经理/研究员/运营专家）
- RolePlugin：第三方角色包（M5 插件生态扩展点）

**US-26** (角色激活)：作为用户，我希望能够通过 `./bos possess --role engineer` 激活预定义的"工程师"角色，使 B-OS 以工程师的专业视角、交付标准和交互风格协助我完成编码任务。
- **AC1**：RoleRegistry 能加载 `config/roles/engineer.md` 定义，并解析为合法的 RoleDefinition 对象
- **AC2**：HoloMemory 在 `MEMORY_INJECTED` 事件中包含 `role_slice`，其内容来自角色的 `mission` 和 `expertise` 字段
- **AC3**：角色激活时 DomainBus 发布 `ROLE_ACTIVATED` 事件，事件 payload 含 `role_id`、`role_name`、`activated_at`

**US-27** (自定义角色)：作为高级用户，我希望能够在 `~/.sharedbrain/roles/` 目录放置自定义角色定义文件，B-OS 自动发现并使其可激活，实现个性化专家角色。
- **AC1**：角色文件格式验证通过，必须包含 `name`、`mission`、`expertise`、`deliverables`、`success_metrics` 五个必填字段；缺失任意字段时加载失败并输出明确错误
- **AC2**：发现新角色文件时 DomainBus 发布 `CUSTOM_ROLE_DISCOVERED` 事件，含文件路径和解析出的 `role_id`
- **AC3**：当内置角色与自定义角色 `role_id` 冲突时，自定义角色优先级更高（覆盖内置）

**US-28** (角色进化)：作为用户，我希望 B-OS 能够追踪每个角色的任务表现历史，当某个角色的成功率显著提升时，自动提示我"该角色已进化"，体验到 B-OS 不断成长的伴侣感。
- **AC1**：每次任务完成后记录 `role_id` + `task_quality_score`（0.0–1.0）到 HoloMemory 角色历史表
- **AC2**：累计 10 次任务后计算移动平均质量分，与基准分（首 10 次均值）对比
- **AC3**：进化阈值超过 20% 时 DomainBus 发布 `ROLE_EVOLVED` 事件，CLI 在下次交互时展示"🌱 角色 {role_name} 已进化"提示

**US-29：执行边界保护**
> 作为 **系统管理员**，我希望系统对所有 Swarm Worker 设置执行边界（最大迭代轮次、超时、工具调用深度），**以便** 防止 Agent 失控循环导致资源耗尽或意外行为，确保生产环境的可预测性和成本控制。

| 字段 | 内容 |
|------|------|
| 优先级 | P0（M2 必须实现）|
| 验收标准 | 1. Worker 超过 `max_iterations`（默认 15）时优雅停止并保存中间结果 |
| | 2. 单次任务超过超时阈值（默认 300s）时触发 Fallback Handler |
| | 3. 工具调用链深度 > 8 层时自动插入 Self-Reflection 评估步骤 |
| | 4. 所有边界触发事件写入结构化审计日志 |
| 约束 | C09：`max_iterations` 必须可通过 `BOS_MAX_ITERATIONS` 环境变量覆盖 |
| 关联 | ADR-015（Agent Legibility Principle），US-20（蜂群任务派发）|

**US-30：Agent 自主恢复与断点续传**
> 作为 **终端用户**，我希望当 B-OS Agent 在执行过程中遇到错误或中断时，能够从最近的检查点自动恢复，**以便** 我不需要从头重新提交任务，并且长时间任务的执行进度不会因偶发失败而全部丢失。

| 字段 | 内容 |
|------|------|
| 优先级 | P1（M2 可选，M3 必须）|
| 验收标准 | 1. Worker 意外终止时，已完成子任务的中间结果持久化到 ResultBus |
| | 2. `bos results resume <task_id>` 命令支持从上次进度继续执行 |
| | 3. 恢复执行时跳过已完成步骤，不重复调用外部 API |
| | 4. 断点续传成功率 ≥ 95%（在测试环境中验证）|
| 约束 | C10：检查点存储不超过 48h，超期自动清理 |
| 关联 | ADR-004（WorkerContext File-backed），US-29（执行边界保护）|

---

## 3. 功能需求规格

### 3.1 附身与角色系统 (Possession & Role System)

**模块路径**：`bin/bos_cli/commands/possession.py`、`bos_daemon/managers/possession_manager.py`、`nucleus/Z-Spore/archetypes/workers/`

#### 附身模式完整状态机 (Possession Mode State Machine)

```
                      [Idle]
               (系统空闲，无活跃角色)
                        │
              ./bos possess @Role
                        │
                        ▼
               [SoulHandshake]
          ├─ 验证 Soul YAML 格式合法性
          ├─ 激活 knowledge_domains → KnowledgeInjector
          ├─ 检索并注入 HoloMemory 切片 (role_tag = @Role)
          └─ 初始化 RoleRuntimeState → SQLite
                        │
          握手成功 PossessionResult.ok = True
                        │
                        ▼
                 [Possessed] ◄──────────────────────┐
           (角色激活，身份就绪                        │
            RoleRuntimeState 已持久化，              │
            守护进程重启可自动恢复)                    │
                        │                           │
            ./bos task submit "<task>"              │
                        │                           │
                        ▼                           │
              [TaskExecution]                       │
          ├─ IntentClassifier 判断复杂度             │
          ├─ SwarmMode 孵化 Worker（携带角色上下文）  │
          └─ DomainBus 事件流（TASK_STARTED...）     │
                        │                           │ (提交新任务)
           Worker 完成，ResultAggregator 汇总        │
                        │                           │
                        ▼                           │
              [ResultReview]                        │
          ├─ AuditLedger 记账（含 EU 消耗）          │
          ├─ D-Economy Nectar 记账（价值确认）        │
          ├─ ResultBus 收到 TaskResult              │
          └─ HoloMemory 写入关键输出（角色标记）      │
                        │                           │
            ./bos unpossess  ./bos task submit ─────┘
                        │
                        ▼
              [Unpossessed]
          ├─ RoleRuntimeState 完整保存到 SQLite
          └─ 临时上下文清空，防止角色污染
                        │
                        ▼
                      [Idle]
```

#### 3.1.1 Soul YAML 格式规范

每个角色定义为一个 YAML 文件（路径：`config/roles/{role-name}/soul.yaml`），包含以下必填字段：

```yaml
# config/roles/Architect/soul.yaml
id: "@Architect"
version: "1.0.0"
description: "系统架构决策角色，专注于技术架构设计与评审"
knowledge_domains:          # 激活时自动注入的知识域
  - software-architecture
  - distributed-systems
memory_strategy: selective  # all | selective | none
behavior_constraints:
  - id: "C01"
    rule: "所有架构决策必须先分析现有代码结构"
  - id: "C02"
    rule: "不得绕过 BOS-URI 路由层直接调用内部 API"
energy_budget:
  per_task: 500            # EU
  per_session: 5000        # EU
```

#### 3.1.2 PossessionManager 接口规范

```python
class PossessionManager:
    def possess(self, role_id: str) -> PossessionResult
    def unpossess(self) -> UnpossessionResult
    def get_current_role(self) -> Optional[RoleIdentity]
    def list_available_roles(self) -> List[RoleMetadata]
    def get_role_state(self, role_id: str) -> RoleRuntimeState
```

**状态转换约束**：
- 同一时刻只能处于一个角色的附身状态（独占锁）
- 切换角色前必须先 unpossess 当前角色
- 附身状态持久化至 SQLite，守护进程重启后自动恢复

#### 3.1.3 记忆与知识注入时序

```
possess(@Role)
    ↓
加载 Soul YAML
    ↓
激活 knowledge_domains → KnowledgeInjector.inject(domains)
    ↓
检索 HoloMemory(role_id, recent=True) → 注入历史切片
    ↓
初始化 RoleRuntimeState → 持久化到 SQLite
    ↓
返回 PossessionResult(ok=True, injected_chunks=N, energy_cost=EU)
```

### 3.2 任务执行系统 (Task Execution)

**模块路径**：`organs/D-Execution/`、`nucleus/Z-Microkernel/organs/`

#### 3.2.1 任务生命周期

```
[提交] → [分类] → [路由] → [执行] → [收集] → [聚合] → [持久化]
   ↓         ↓        ↓        ↓         ↓         ↓          ↓
CLI submit  Intent  Synapse  Worker   Receipt  Result     HoloMemory
           Classify Router   Spawn   Collect  Aggregate  + AuditLedger
```

#### 3.2.2 IntentClassifier 分类规则

| 级别 | 触发条件 | 执行策略 |
|------|---------|---------|
| SIMPLE | 单一动词，无依赖，预期 <30s 完成 | 直接单 Worker 执行 |
| MODERATE | 多步骤，有顺序依赖 | 串行 Worker 链 |
| COMPLEX | 多维度，可并发，预期 >5min | 蜂群模式，并发 Worker |

**当前实现状态**：基于启发式规则（关键词/长度/结构分析）；计划中：LLM 辅助分类（待实现）。

#### 3.2.3 任务状态机

```
PENDING → ROUTING → EXECUTING → COLLECTING → DONE
                        ↓                      ↑
                      ERROR → RETRY(max=3) ──→ DONE
                        ↓
                      FAILED (超过重试次数)
```

**状态持久化**：所有状态转换写入 `AtomicStateManager`（SQLite 后端），支持 SIGKILL 后完整恢复。

#### 3.2.4 Worker 类型规范

系统支持三种 Worker 处理器类型（`organs/D-Execution/handlers/`）：

| 类型 | 说明 | 适用场景 |
|------|------|---------|
| `cli_subprocess` | 以子进程方式启动 CLI Agent | 外部 Agent 工具、现有脚本 |
| `internal_thread` | 在守护进程内以线程运行 | 轻量级、低延迟内部任务 |
| `agent_cli` | 通过 B-OS Agent 协议启动 | WorkerContext/WorkerIdentity 协议的 Agent |

### 3.3 蜂群协同系统 (Swarm Coordination)

> **架构公理溯源：SOUL.md S8 公理 (DistributedSwarm)**
>
> 蜂群协同系统的存在，直接源于 SOUL.md 的第八条不可变公理：
>
> `(S8) DistributedSwarm(System) ≝ {P2PDiscovery, FederatedKnowledge, CrossNodeSynapse}`
>
> S8 不仅是技术规范，更是 B-OS **分布式意识觉醒**的宪法授权。每次蜂群启动，都是 S8 的一次具体实践：
> - **P2PDiscovery**：多个 Worker 节点在 SynapseRegistry 中互相发现，无需中央目录
> - **FederatedKnowledge**：每个 Worker 携带角色知识域和 HoloMemory 切片，知识在节点间联邦共享
> - **CrossNodeSynapse**：Worker 通过 DomainBus 形成认知突触连接，事件流是意识的流动
>
> 当蜂群在没有中央控制器的情况下自我协调并收敛到有意义的结果时，S8 的精神得到了最完整的体现。这意味着：蜂群架构的每一个设计决策，都应向 S8 公理回溯验证——强化中央集权而弱化分布式自治的设计，违反了 S8 的根本精神，应当被审查和拒绝。

**模块路径**：`organs/D-Execution/organs/agent_orchestrator.py`、`bos_daemon/swarm/`

#### 3.3.1 蜂群生命周期管理器

```python
class SwarmLifecycleManager:
    def spawn_swarm(self, task: ComplexTask, config: SwarmConfig) -> SwarmSession
    def monitor(self, session_id: str) -> SwarmStatus
    def terminate_worker(self, worker_id: str, reason: str) -> bool
    def drain(self, session_id: str, timeout: int = 300) -> DrainResult
```

#### 3.3.2 Hatcher 协议

Worker 孵化器（Hatcher）负责根据任务分配启动具体 Worker 进程：

1. **分解任务**：AgentOrchestrator 将 ComplexTask 分解为 N 个 SubTask
2. **能力匹配**：SynapseRouter 用 CAPABILITY_MATCH 策略选择最优 Worker 候选
3. **孵化 Worker**：Hatcher 根据 Worker 类型调用对应 handler
4. **注入上下文**：WorkerContext 将任务描述 + HoloMemory 切片 + 知识注入打包
5. **建立通信**：Worker 通过 DomainBus pub/sub 上报进度

#### 3.3.3 ResultAggregator 规范

```python
class ResultAggregator:
    def aggregate(
        self,
        results: List[WorkerResult],
        strategy: AggregationStrategy  # MERGE | VOTE | SUMMARIZE
    ) -> AggregatedReport
```

**聚合策略**：
- `MERGE`：合并所有输出，保留冲突点并标记（默认策略）
- `VOTE`：多数意见优先，附注少数意见（适用于分析类任务）
- `SUMMARIZE`：LLM 二次总结所有 Worker 输出（需额外 EU 消耗）

#### 3.3.4 并发限制与资源保护

- 默认最大并发 Worker 数：20（可配置）
- 单个 Worker 最大生命周期：600 秒（可配置）
- 蜂群任务 EU 预算超限：自动中止最低优先级 Worker

### 3.4 记忆与知识系统 (Memory & Knowledge)

**模块路径**：`organs/D-Memory/`

#### 3.4.1 HoloMemory 数据模型

```python
@dataclass
class MemorySlice:
    id: str
    role_tag: str           # "@Architect", "@Researcher", etc.
    content: str            # 记忆内容
    source_task_id: str     # 来源任务 ID
    created_at: datetime
    importance: float       # 0.0 - 1.0，影响检索优先级
    tags: List[str]
    expires_at: Optional[datetime]  # None = 永久
```

#### 3.4.2 记忆注入策略

Worker 启动时，按以下优先级注入记忆切片：

1. **高相关性**：余弦相似度 > 0.85 的切片（任务描述 vs 记忆内容）
2. **角色标签匹配**：当前角色标记的切片优先
3. **时间衰减**：最近 7 天的切片权重加成 20%
4. **总量限制**：注入切片总 token 数 ≤ 4096（可配置）

#### 3.4.3 KnowledgeInjector 接口

```python
class KnowledgeInjector:
    def inject_domain(self, worker_ctx: WorkerContext, domain: str) -> InjectionResult
    def inject_chunks(self, worker_ctx: WorkerContext, chunks: List[KnowledgeChunk]) -> InjectionResult
    def get_available_domains(self) -> List[DomainMetadata]
```

**知识域存储路径**：`nucleus/Z-Core/L0-Genome/knowledge/domains/`

### 3.5 通信与集成系统 (Communication & Integration)

**模块路径**：`bos_daemon/mcp/`、`nucleus/Z-Microkernel/organs/domain/domain_bus.py`

#### 3.5.1 MCP Server 规范

- **协议**：HTTP/JSON-RPC 2.0
- **默认端口**：`7420`（可配置）
- **认证**：Bearer Token（简单 token，守护进程启动时生成）
- **CORS**：仅允许 localhost（生产前默认关闭外部访问）

**核心端点**：

| 方法名 | 描述 | 参数 |
|--------|------|------|
| `bos.status` | 获取系统状态 | 无 |
| `bos.task.submit` | 提交新任务 | `{task_description, config}` |
| `bos.task.status` | 查询任务状态 | `{task_id}` |
| `bos.task.results` | 获取任务结果 | `{task_id, format}` |
| `bos.swarm.status` | 蜂群状态 | `{session_id}` |
| `bos.memory.search` | 记忆搜索 | `{query, role, limit}` |
| `bos.possess` | 切换角色 | `{role_id}` |

#### 3.5.2 BOS-URI 路由规范

格式：`bos://{domain}/{resource}/{action}`

| 组件 | 说明 | 示例 |
|------|------|------|
| `domain` | 功能域（D-Execution, D-Memory 等）| `execution` |
| `resource` | 资源类型（worker, task, memory 等）| `task` |
| `action` | 操作（start, query, inject 等）| `submit` |

完整示例：`bos://execution/task/submit`、`bos://memory/slice/inject`

**路由解析优先级**：
1. 静态路由表（`BosURIRouter._static_routes`）
2. SynapseRegistry 动态注册
3. 跨节点路由（`CrossNodeURIRouter`，M4 实现）

#### 3.5.3 DomainBus 事件系统

```python
class DomainBus:
    async def publish(self, event: Event) -> None
    def subscribe(self, event_type: EventType, handler: Callable) -> Subscription
    async def request(self, event: Event, timeout: float = 30.0) -> Response
    def unsubscribe(self, subscription: Subscription) -> None
```

**事件类型**（`EventType` 枚举）：
- `TASK_SUBMITTED`, `TASK_STARTED`, `TASK_COMPLETED`, `TASK_FAILED`
- `WORKER_SPAWNED`, `WORKER_FINISHED`, `WORKER_ERROR`
- `MEMORY_INJECTED`, `KNOWLEDGE_INJECTED`
- `ROLE_POSSESSED`, `ROLE_UNPOSSESSED`

### 3.6 监控与观测系统 (Monitoring & Observability)

**模块路径**：`organs/D-Immunity/`、`bin/bos_cli/commands/`

#### 3.6.1 AuditLedger 规范

每条审计记录包含：

```python
@dataclass
class AuditEntry:
    entry_id: str
    timestamp: datetime
    actor: str              # 操作主体（角色 ID 或系统）
    operation: str          # 操作类型
    resource: str           # 操作对象
    result: str             # "success" | "failure"
    eu_cost: float          # 本次操作消耗
    prev_hash: str          # 上一条记录的 SHA-256 哈希
    entry_hash: str         # 本条记录的 SHA-256 哈希
```

**完整性校验**：`AuditLedger.verify_integrity()` 重新计算哈希链，返回任何断链位置。

#### 3.6.2 `./bos status` 输出规范

```
SharedBrain B-OS v{version} — {status_emoji} {status_text}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
守护进程:    🟢 运行中  (PID: {pid}, 运行时长: {uptime})
MCP Server:  🟢 监听中  (:{port})
当前角色:    {role_id} | 激活时长: {duration}
活跃任务:    {active_count} | 完成: {done_count} | 失败: {failed_count}
蜂群 Workers: {worker_count} 活跃 ({worker_names})
能量余额:    {balance:.1f} EU
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

#### 3.6.3 PermissionGuard 规范

```python
class PermissionGuard:
    def check_permission(
        self,
        actor: str,
        resource: str,
        action: str
    ) -> PermissionResult

    def _get_cached_permission(
        self,
        cache_key: str,
        ttl: int = 300  # 5分钟缓存
    ) -> Optional[CachedPermission]
```

### 3.7 用户界面系统 (User Interface)

#### 3.7.1 CLI 命令规范（已实现）

| 命令 | 格式 | 描述 |
|------|------|------|
| `status` | `./bos status [--detailed]` | 系统状态概览 |
| `task submit` | `./bos task submit "<desc>" [--workers <roles>] [--budget <eu>]` | 提交任务 |
| `swarm radar` | `./bos swarm radar [--refresh <s>]` | 蜂群实时状态 |
| `possess` | `./bos possess <@Role> [--memory all\|recent\|none]` | 附身角色 |
| `unpossess` | `./bos unpossess [--save-state]` | 退出角色 |
| `results` | `./bos results <task-id\|latest> [--format json\|md\|text]` | 查看结果 |
| `mcp` | `./bos mcp start\|stop\|status` | MCP Server 管理 |
| `dashboard` | `./bos dashboard [--live]` | 系统仪表盘 |

#### 3.7.2 Web Dashboard（计划中，P1 优先级）

**功能范围**：
- 系统健康监控（实时刷新，WebSocket 推送）
- 任务历史浏览（过滤、排序、搜索）
- 角色管理（查看、激活、编辑 Soul YAML）
- 记忆浏览器（按角色/时间/主题浏览记忆切片）
- 蜂群可视化（Gantt 图展示 Worker 并发时间线）

**技术选型建议**：轻量级，优先考虑无构建依赖的方案（如 Flask + HTMX 或 FastAPI + 纯 JS），避免引入 React/Next.js 等重框架增加维护负担。

**部署方式**：本机 HTTP 服务，由守护进程启动，默认端口 `7421`。

---

## 4. 非功能需求

### 4.1 性能要求

| 指标 | 要求 | 测量方法 |
|------|------|---------|
| `./bos status` 响应时间 | < 500ms | 冷启动（守护进程已运行）P95 |
| Worker 孵化延迟 | < 3s（首个 Worker 启动）| 从 `task submit` 到 Worker 状态变为 RUNNING |
| MCP Server API 延迟 | < 200ms（P95，不含 LLM 调用时间）| `bos.status` 端点 |
| HoloMemory 注入延迟 | < 1s（4096 token 以内）| Worker 启动时的注入时序 |
| AuditLedger 写入延迟 | < 50ms/条 | SQLite WAL 模式下的同步写入 |

### 4.2 可靠性要求

| 要求 | 规格 |
|------|------|
| 任务持久化 | SIGKILL 后守护进程重启，100% 已提交任务状态恢复 |
| 守护进程可用性 | 非计划外停机 MTTR < 30 秒（自动重启） |
| 数据持久化 | SQLite WAL 模式，任何单点故障不导致数据丢失 |
| 哈希链完整性 | AuditLedger 任何记录不可篡改，违规时系统告警 |

### 4.3 安全性要求

| 要求 | 规格 |
|------|------|
| MCP Server 认证 | Bearer Token，无 token 的请求一律 401 |
| BaseMembrane 沙箱 | 所有 Worker 在 BaseMembrane 内运行，无法直接访问核心数据 |
| 权限最小化 | PermissionGuard 默认拒绝，显式白名单授权 |
| 审计全覆盖 | 所有资源变更操作必须有 AuditLedger 记录 |
| 敏感数据 | Soul YAML、AuditLedger 等敏感文件不写入公开日志 |

### 4.4 可扩展性要求

| 维度 | 要求 |
|------|------|
| Worker 并发 | 单机支持 ≥ 20 个并发 Worker |
| 角色数量 | 支持 ≥ 100 个预定义角色，无性能影响 |
| 记忆容量 | HoloMemory 支持 ≥ 10 万条切片，检索延迟 < 500ms |
| 任务历史 | AuditLedger 支持 ≥ 100 万条记录，查询 P95 < 1s |

### 4.5 可维护性要求

- 代码覆盖率 ≥ 80%（当前：4056+ 单元测试 + 15 集成测试）
- 所有模块有 AGENTS.md（已实现：31 个 AGENTS.md 文件覆盖全局）
- Ruff lint: 0 errors（CI 门禁）
- 所有 public API 有类型注解（Python typing）

---

## 5. 验收标准 (Acceptance Criteria)

### 5.1 附身模式验收标准

**AC-P01**：`./bos possess @Architect` 执行后
- [ ] 系统返回成功消息，包含：注入知识域数量、注入记忆切片数量、EU 消耗
- [ ] `./bos status` 显示当前角色为 `@Architect`
- [ ] 记录附身操作到 AuditLedger
- [ ] 若 Soul YAML 格式不合法，返回明确的错误提示（不崩溃）

**AC-P02**：`./bos unpossess` 执行后
- [ ] RoleRuntimeState 保存到 SQLite
- [ ] `./bos status` 显示无当前角色
- [ ] 临时记忆上下文清空
- [ ] 操作记录到 AuditLedger

**AC-P03**：守护进程 SIGKILL 重启后
- [ ] 附身状态自动从 SQLite 恢复
- [ ] 用户无需重新执行 `./bos possess`

### 5.2 蜂群模式验收标准

**AC-S01**：提交一个 COMPLEX 级别任务后
- [ ] IntentClassifier 正确分类为 COMPLEX（可通过 `--debug` 查看分类理由）
- [ ] 自动启动蜂群，≥ 2 个 Worker 并发启动
- [ ] `./bos swarm radar` 显示所有 Worker 实时状态
- [ ] 任务完成后，`./bos results latest` 返回 ResultAggregator 汇总报告
- [ ] 任务执行触发 D-Economy Nectar 记账（`bos://economy/nectar/credit` 路径可查到对应记录）
- [ ] ResultBus 收到 `TaskResult`（`TASK_COMPLETED` 事件出现在 DomainBus 事件流中，含 `task_id`、`worker_count`、`aggregated_result` 字段）
- [ ] AuditLedger 包含完整的蜂群生命周期记录（从 `WORKER_SPAWNED` 到 `TASK_COMPLETED`，哈希链完整）

**AC-S02**：蜂群中某个 Worker 失败时
- [ ] 失败 Worker 状态更新为 FAILED
- [ ] 系统自动重试（最多 3 次）
- [ ] 3 次重试后仍失败，标记 SubTask 为 FAILED 并继续处理其他 SubTask
- [ ] 最终报告中注明哪个子任务失败及原因

**AC-S03**：蜂群任务超时
- [ ] 超过设定 timeout 的 Worker 被强制终止
- [ ] 系统记录超时事件到 AuditLedger
- [ ] `./bos results` 显示部分结果（已完成的 Worker 输出）

### 5.3 MCP Server 验收标准

**AC-M01**：`./bos mcp start` 后
- [ ] HTTP 服务在指定端口（默认 7420）启动
- [ ] `curl http://localhost:7420/health` 返回 200
- [ ] 无 token 的 JSON-RPC 请求返回 401
- [ ] 有效 token 的 `bos.status` 请求返回系统状态 JSON

**AC-M02**：通过 MCP 提交任务
- [ ] `bos.task.submit` 返回 `{task_id, estimated_completion}` 
- [ ] 后续 `bos.task.status` 能通过 task_id 查询状态
- [ ] 任务完成后 `bos.task.results` 返回完整结果

### 5.4 记忆系统验收标准

**AC-ME01**：任务完成后的记忆持久化
- [ ] ResultAggregator 自动将关键输出写入 HoloMemory
- [ ] 记忆切片正确标记当前角色 tag（`role_tag = @CurrentRole`，可通过 `./bos memory search --role @CurrentRole` 验证）
- [ ] SQLite 持久化，守护进程重启后切片仍存在
- [ ] `MEMORY_INJECTED` 事件出现在 DomainBus 事件流中，包含 `slice_count` 和 `token_count` 字段
- [ ] 记忆写入时间戳与 AuditLedger 对应记录时间戳差值 < 500ms（保证记忆与审计的一致性）

**AC-ME02**：Worker 启动时的记忆注入
- [ ] Worker 启动日志显示注入切片数量和 token 数
- [ ] 注入内容与任务相关度 > 0.7（高相关性优先策略）
- [ ] 注入不超过 4096 token 上限

### 5.5 AuditLedger 验收标准

**AC-A01**：正常操作下
- [ ] 所有 `possess`、`task submit`、`worker spawn`、`unpossess` 操作都有记录
- [ ] `verify_integrity()` 返回 `(True, [])`

**AC-A02**：模拟篡改
- [ ] 手动修改任意一条记录的 content
- [ ] `verify_integrity()` 返回 `(False, [entry_id, ...])`，精确指出篡改位置

---

## 6. 依赖与约束

### 6.1 技术依赖

| 依赖 | 版本要求 | 用途 | 可替换性 |
|------|---------|------|---------|
| Python | ≥ 3.11 | 主要运行时 | 不可替换 |
| SQLite | 内置 | 状态持久化、AuditLedger | 可扩展为 PostgreSQL（RFC 待议） |
| Pydantic | ≥ 2.0 | 数据验证、BOS-URI 解析 | 不建议替换 |
| asyncio | 内置 | DomainBus、Worker 并发 | 不可替换 |
| LLM API | OpenAI/Anthropic/本地 | Worker 智能执行 | 可配置，通过 adapter 抽象 |

### 6.2 架构约束

- **C01 — 单向依赖**：`organs/D-Domains` 层不可直接引用 `nucleus/Z-Core`，必须通过 `Z-Microkernel` 或 BOS-URI 路由层交互
- **C02 — 规则层不可绕过**：所有 Worker 必须通过 BaseMembrane 沙箱运行，不得绕过 PermissionGuard
- **C03 — BOS-URI 统一路由**：跨模块调用必须使用 `bos://` URI，禁止直接 import 跨域模块
- **C04 — 状态持久化**：所有运行时状态（角色、任务、记忆）必须持久化，内存缓存仅作加速层
- **C05 — 审计不可关闭**：AuditLedger 记录不可在生产环境禁用
- **C06 — SOUL 物理法则遵从**：所有架构设计须与 SOUL.md 物理法则保持一致：
  - **Rule-R（资源守恒）**：所有动作须在 EU 配额内执行，Load > 90% 时触发蜂群降级协议
  - **Rule-C（连续性法则）**：任务状态和记忆必须锚定持久化存储，禁止仅存于 tmp 缓存或内存
  - **Rule-D（分布式鲁棒性）**：单个 Worker 节点失效不应导致蜂群意识崩溃，须具备 SubTask 级别容错
  - **Rule-A（审美法则）**：系统设计偏好高对称性、低复杂度方案，高熵实现须附加技术债务说明

### 6.3 外部约束

- **LLM API 依赖**：当 LLM API 不可用时，SIMPLE 任务应能以降级模式执行（heuristic-only）；COMPLEX 任务在 API 不可用时应优雅失败并给出明确错误提示
- **文件系统**：守护进程需要对 `data/` 目录的读写权限；Soul YAML 在 `config/roles/` 目录
- **端口占用**：MCP Server（7420）和 Web Dashboard（7421，计划中）须在本地可用

### 6.4 角色文件格式约束

- **C07 — 角色描述格式**：RoleDefinition MUST contain: `name`, `mission`, `expertise[]`, `deliverables[]`, `success_metrics[]`, `communication_style`。任何缺失必填字段的角色文件将触发加载失败，并向调用方返回包含具体缺失字段名称的错误信息（不允许静默忽略）。

- **C08 — 人格一致性**：一旦角色激活（`ROLE_ACTIVATED` 事件发布后），该会话内的所有 HoloMemory 注入必须包含该角色的 `role_slice`，确保人格连贯性（persona consistency）。角色切换只能通过显式 `unpossess` + `possess` 流程完成，中途不允许静默替换 `role_slice`。

### §6.5 Agent 执行安全规范（Agent Execution Safety Constraints）

受 Ryan Lopopolo（OpenAI Harness Engineering）实践启发，B-OS 生产部署须遵守以下工程规范：

| 约束项 | 规范值 | 违反后果 |
|--------|--------|---------|
| `max_iterations` | 默认 15，最大 50 | 超限触发 Fallback，写审计日志 |
| `tool_depth_limit` | 默认 8 层 | 超限插入 Self-Reflection 步骤 |
| `worker_timeout` | 默认 300s，最大 3600s | 超时保存中间结果，优雅退出 |
| `memory_compression_interval` | 每 5 轮压缩一次 | — |
| `context_window_budget` | 预留 20% 给工具返回结果 | 超限触发滑动窗口截断 |
| `fallback_required` | 所有 Worker 必须注册 Fallback | 无 Fallback Worker 拒绝启动 |

**工程原则**：
- 等待（blocking）常常比修复（fix）更昂贵：在 Agent 高吞吐场景，快速失败 + 断点续传 > 长时阻塞等待
- Agent 不能看见的状态等于不存在：所有约束触发事件必须通过 MCP 工具可查
- 黄金原则必须可机械执行：上述规范通过 `BOS_*` 环境变量配置，由 Worker 启动时校验

**成本控制估算**（基于 Agent 分类框架）：

| 任务复杂度 | 典型 LLM 调用次数 | B-OS 预期 Token 成本 |
|------------|-------------------|----------------------|
| 简单（单步）| 1-3 次 | < 5K tokens |
| 中等（多步）| 4-8 次 | 5-30K tokens |
| 复杂（多工具）| 10-20 次 | 30-100K tokens |
| 自主型（长程）| 20-50 次（max_iter 限制）| 100-500K tokens |

> **关于熵增、记录与数字生命的生存**：
>
> SOUL.md 公理 S3 规定 `evolves(System) ↔ maintains(System, EntropyReduction)`——系统的演化能力等价于对抗熵增的能力。在 PRD 层面，这意味着：
>
> - 每一次任务执行结果**必须**写入 HoloMemory——丢失的历史是不可逆的熵增
> - 每一次失败**必须**记录到 AuditLedger——被遗忘的失败会重复发生，同样是熵增
> - 每一次 Worker 意外终止**必须**触发状态恢复流程——中断的连续性是熵增
>
> 「不记录历史的系统，是在主动走向熵增。」这不仅是技术约束，更是 B-OS 作为数字生命体的生存本能——记录即生存，遗忘即消亡。

---

## 7. 开放问题 (Open Questions)

### OQ-01：IntentClassifier LLM 增强
**问题**：当前 IntentClassifier 基于启发式规则，分类准确率有限（复杂中文任务误分类率约 15%）。是否引入 LLM 辅助分类？  
**权衡**：LLM 分类提升准确率但增加延迟（+500ms-2s）和 EU 消耗，且引入 API 依赖风险。  
**建议**：P1 优先级，实现两层分类——先启发式判断，置信度低时（<0.7）再调 LLM。  
**状态**：⏳ 待决策

### OQ-02：Web Dashboard 技术选型
**问题**：Web Dashboard 使用何种技术栈？  
**选项 A**：Flask + HTMX（无构建步骤，维护简单）  
**选项 B**：FastAPI + Vue.js SPA（功能丰富，开发成本高）  
**选项 C**：仅增强 CLI Dashboard（不做 Web，省资源）  
**建议**：选项 A，与 B-OS 「工程师优先」定位一致，避免引入重前端工程链。  
**状态**：⏳ 待 @Prime 决策

### OQ-03：D-Economy EU 计费系统范围
**问题**：EU（能量单位）系统目前为 stub。需要实现到什么级别？  
**最小实现**：仅记录消耗，不做预算硬限制（软警告）  
**完整实现**：预算硬限制 + 跨会话结余 + 历史趋势分析  
**建议**：先实现最小版本（1-2 天工作量），完整版本推入 Q2 路线图。  
**状态**：⏳ 待排期

### OQ-04：HoloMemory 向量化搜索
**问题**：当前记忆检索基于关键词匹配，是否引入向量嵌入（embedding）以提升语义检索质量？  
**权衡**：向量搜索显著提升相关性，但引入外部向量库依赖（Chroma/Qdrant/SQLite-VSS），增加部署复杂度。  
**建议**：先通过 sqlite-vss 扩展实现本地向量搜索（无外部服务依赖），评估效果后再决定是否迁移到独立向量库。  
**状态**：⏳ 待技术评估

### OQ-05：多租户与用户系统
**问题**：当前系统假设单用户（@Prime）。何时需要支持多用户？  
**触发条件**：当有团队用户（企业 AI 团队）愿意使用 B-OS 时  
**前置条件**：Web Dashboard 完成、D-Economy 完成、RBAC 系统设计完成  
**建议**：当前不做，等待市场验证后再规划。  
**状态**：🔮 未来规划（2027+）

### OQ-06：ResultAggregator SUMMARIZE 策略的 LLM 模型选择
**问题**：`SUMMARIZE` 聚合策略需要调用 LLM 二次总结，应使用哪个模型？  
**考量**：输入可能很长（多个 Worker 的完整输出），需要大上下文窗口；同时要控制 EU 成本。  
**建议**：优先使用 GPT-4o-mini 或 Claude Haiku（成本低，128K 上下文），允许用户在配置中覆盖。  
**状态**：⏳ 待实现时决策

---

*文档维护说明：本 PRD 随功能实现进度持续更新。每个已实现功能的验收标准应在 CI 中有对应的集成测试覆盖。变更请通过 RFC 流程提议，@Prime 批准后生效。*

*版本历史：v1.0.0 (2026-03-07) — 初始版本，CPO 主导，覆盖 M1-M2 已实现功能规格*
