---
Type: Document
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Created: 2026-03-07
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
*文档维护说明：本 PRD 随功能实现进度持续更新。每个已实现功能的验收标准应在 CI 中有对应的集成测试覆盖。变更请通过 RFC 流程提议，@Prime 批准后生效。*

*版本历史：v1.0.0 (2026-03-07) — 初始版本，CPO 主导，覆盖 M1-M2 已实现功能规格*
