---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Layer: L1
Domain: docs
Authority: docs/AGENTS.md
Summary: Task backlog for the Hive Sovereignty Program under the HIVE-CONTINUUM execution frame.
Tags:
- tasks
- backlog
- sovereignty
- hive
---

# Hive Sovereignty Program Tasks

## 🗺️ 位置与职责

本文件是 Hive Sovereignty Program 的活跃任务清单，负责记录 sovereignty 基础、HIVE-CONTINUUM seams、运行治理与第一实施 slice 的执行面状态。

## 📁 路由表

- 下一阶段计划：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- 形式分层：`/Volumes/Workspace/SharedBrain/docs/20-architecture/40-vnext-layer-model.md`
- contract map：`/Volumes/Workspace/SharedBrain/docs/20-architecture/41-hive-continuum-contract-map.md`
- 当前任务清单：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 核心协议：`/Volumes/Workspace/SharedBrain/docs/20-architecture/protocols/`
- 发布准备：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`

## ✍️ 操作规范

- 只把已完成且有实现/测试/文档支撑的事项标记为完成。
- 该文件用于执行面追踪，不替代蓝图和协议文档本身。
- 涉及主权、记忆、装配、附身、collective runtime、multimodal、continuity、federation、legacy 的变更，应优先同步本任务清单和对应 contract。

## Phase 1 — 定义期

- [x] 完成当前实现复评
- [x] 完成双轨蓝图设计
- [x] 完成实施计划
- [x] 落盘恢复记忆
- [x] 创建 active program 入口
- [x] 创建 operating model RFC
- [x] 冻结术语表
- [x] 建立 Node Identity Contract
- [x] 建立 Sovereignty & Possession Contract
- [x] 建立 Memory Mount Contract
- [x] 建立 Role / Skill / Tool Assembly Contract
- [x] 建立 Collective Runtime Contract

## Phase 2 — 收束期

- [x] 补齐 `WorkerContext` 治理字段设计
- [x] 补齐 `PossessionSession` 主权字段设计
- [x] 让 `RoleRegistry` 支持数字生命模板兼容解析
- [x] 为 `DomainCapabilityCatalog` 增加治理元数据
- [x] 为 extension manifest 增加主权、风险、挂载信息
- [x] 建立第一版 compatibility adapters

## Phase 3 — 编排期

- [x] 定义 cockpit mode 运行协议（第一版 contract）
- [x] 定义 collective runtime 编排契约（第一版 contract）
- [x] 定义外部 AgentCLI / MCP / A2A onboarding 机制（第一版 contract）
- [x] 定义节点装配流程（第一版 contract）
- [x] 定义 lineage record 结构
- [x] 将 `WorkerDispatcher.dispatch_to_swarm()` 映射到主权 / cockpit `soul_context`
- [x] 将 orchestration metadata 映射到 swarm 结果聚合与报告渲染
- [x] 将 orchestration metadata 沿 `TaskResult` / `ResultBus` / CLI 结果面持久化

## Phase 4 — 治理期

- [x] 建立 freeze / downgrade / reclaim SOP（第一版 contract）
- [x] 建立 release readiness checklist
- [x] 建立 monitoring / audit / ops runbook
- [x] 形成第一轮 quarterly review 模版
- [x] 建立 `bos governance audit-results` 治理审计结果视图
- [x] 将治理审计结果映射到最小 lineage / governance 状态快照
- [x] 在治理审计结果中投影最后治理动作与原因
- [x] 建立 `bos governance apply-action` 最小治理动作入口
- [x] 在 runbook / RFC 中补齐治理动作与审计回写闭环
- [x] 建立 `apply-action -> audit-results` 跨进程 CLI + SQLite 端到端集成验证
- [x] 将 `FROZEN / RECLAIMED / DEGRADED` 接入 `dispatch_to_swarm()` 运行门禁
- [x] 建立 `SwarmLifecycleManager.apply_governance_action()` 活跃 worker 运行治理入口
- [x] 将 `bos://execution/swarm/governance_action` 对齐到 daemon swarm singleton fallback
- [x] 建立 `live daemon apply-action -> audit-results` 在线治理桥集成验证
- [x] 将活跃 worker 治理状态投影到 `bos swarm radar` 运行可观测面
- [x] 将最后治理动作 / 原因投影到 `bos swarm radar` 运行态观察面
- [x] 为 `bos swarm radar` 增加 `--worker-id` 精确过滤入口
- [x] 为 `bos governance audit-results` 增加 `--worker-id` 精确过滤入口
- [x] 为 `audit-results` 与 `apply-action` 补齐下一步精确观察命令提示
- [x] 建立 `downgrade/restore -> radar/audit` 在线恢复闭环集成验证
- [x] 为 `apply-action --task-id` 补齐批量治理返回语义与按任务观察指引
- [x] 为 `audit-results --task-id` 增加批量治理状态摘要
- [x] 为 `audit-results --task-id` 增加 task 级恢复建议与受影响 worker 排查提示
- [x] 将 `apply-action --task-id` 接入 live daemon task 级 batch runtime 治理桥
- [x] 为 task 级 batch runtime 治理补齐 partial failure / skipped / failed 语义
- [x] 建立 task 级 partial restore -> radar/audit 在线恢复闭环集成验证
- [x] 建立 `bos governance task-summary --task-id` 紧凑治理摘要查询面
- [x] 为 `task-summary` 增加 live runtime impacted worker 提示
- [x] 为 `task-summary` 增加基于 live runtime 风险的 task 级 restore 动作建议
- [x] 为 `task-summary` 增加 batch downgrade / freeze 模板动作建议，并过滤终态 runtime worker
- [x] 为 `task-summary` 固定治理动作建议优先级为 `freeze > downgrade > restore`
- [x] 为 `task-summary` 增加按 live governance 状态裁剪动作建议（`DEGRADED` 跳过 freeze，`FROZEN` 跳过 downgrade）
- [x] 为 `task-summary --json` 增加结构化 `recommended_actions` 输出，供 CLI / daemon / dashboard 复用
- [x] 为 `task-summary --json` 增加 `risk_level` 与 `recommended_priority`，明确先执行哪一步
- [x] 为 `task-summary` 终端输出增加 `Risk / Priority` 摘要行
- [x] 为 `task-summary` 增加 `impacted/live/restorable` 计数摘要，统一文本面与 JSON 面
- [x] 为 `task-summary` 增加 `stability` / `needs_attention` 健康判断，统一文本面与 JSON 面
- [x] 为 `task-summary` 增加 `primary_concern` / `attention_reason`，让上层无需自行拼接关注原因
- [x] 为 `task-summary --json` 增加结构化 `recommended_commands`，供 UI 直接生成命令按钮
- [x] 为 `recommended_commands` 增加 `title` / `intent`，让前端无需自行推断按钮语义
- [x] 为 `recommended_commands` 增加结构化 `args`，支持前端参数化重组命令与表单操作
- [x] 为 `recommended_commands` 增加 `severity` / `badge`，让上层 UI 无需自行推断颜色与视觉层级
- [x] 为 `recommended_actions` 增加 `severity` / `badge`，统一动作对象与命令对象的视觉语义
- [x] 为 `task-summary` 顶层增加 `severity` / `badge`，让上层 UI 无需自行推断整张治理卡片的视觉层级
- [x] 为 `task-summary` 终端输出增加 `Severity / Badge` 摘要行，统一文本面与 JSON / UI 语义
- [x] 为 `task-summary --json` 增加顶层 `hero_action`，让上层 cockpit / dashboard 直接获得主按钮语义
- [x] 为 `hero_action` 增加 `confirmation_required` / `safety_level`，统一主按钮确认弹窗与风险拦截策略
- [x] 为 `hero_action` 增加 `button_style` / `emphasis`，让上层 cockpit 直接渲染主按钮视觉权重
- [x] 为 `hero_action` 增加 `confirmation_prompt`，让上层 UI 无需自行拼接确认弹窗文案
- [x] 建立 `bos governance cockpit --task-id` 最小真实消费面，聚焦 `hero_action` 与 task 风险信号
- [x] 为 `bos governance cockpit --json` 增加 `summary / hero_action / next_commands` 包装，降低上层 UI 拆解成本
- [x] 为 `bos governance cockpit` 增加 `--hero-only`，支持终端快速决策时只看主动作与关键风险
- [x] 为 `bos governance cockpit --json --hero-only` 增加轻量 payload，仅保留 `task_id / hero_action / next_commands`
- [x] 为 `bos governance cockpit` 增加 `--compact` 同义入口，对齐终端快速决策心智模型
- [x] 对齐 `bos governance cockpit --json --compact` 与 `--json --hero-only` 语义，统一轻量 payload 行为
- [x] 为 `bos governance cockpit` 增加 `--copy-command`，输出可直接复制执行的主动作命令
- [x] 将 `--copy-command` 的终端输出升级为更显眼的 `Next Command` 提示，提升快速执行体验
- [x] 为 `--copy-command` 增加兜底逻辑：当 `hero_action.command` 为空时，回退到首条 `next_commands.command`
- [x] 为 `bos governance cockpit --json --compact` 增加顶层 `next_command`，降低上层消费首条命令的拆解成本
- [x] 为 `bos governance cockpit --json --compact` 增加顶层 `hero_command`，降低上层消费主动作命令的拆解成本
- [x] 为 `bos governance cockpit --json --compact` 增加 `commands.hero / commands.next / commands.all` 聚合区，统一轻量命令消费面
- [x] 为 `bos governance cockpit --json --compact` 增加 `commands.primary` 指针，明确主交互命令对象
- [x] 为 `bos governance cockpit --json --compact` 的 `commands.primary/hero/next` 增加 `slot` 字段，降低上层布局映射成本
- [x] 为 `bos governance cockpit --json --compact` 的 `commands.primary/hero/next` 增加 `label` 字段，降低上层按钮文案映射成本
- [x] 为 `bos governance cockpit --json --compact` 的 `commands.primary/hero/next` 增加 `description` 字段，降低上层副文案映射成本
- [x] 为 `bos governance cockpit --json --compact` 的 `commands.primary/hero/next` 增加 `group` 字段，降低上层动作分区映射成本
- [x] 为 `bos governance cockpit` 增加 `--card` 终端卡片视图，聚焦关键治理信号并保持 hero 区输出不变
- [x] 对齐 `bos governance cockpit --card --copy-command`：将 `Next Command` 内嵌进卡片底部，避免终端输出分裂
- [x] 为 `bos governance cockpit --card` 增加 `Hero Status` 行，聚合主按钮样式、风险级别与确认要求
- [x] 为 `bos governance cockpit --card` 增加 `Next Step` 行，直接显示当前最推荐动作标题
- [x] 为 `bos governance cockpit --card` 增加 `Runtime State` 行，直接显示 live runtime 受影响状态摘要
- [x] 在 runbook 与 CLI help 中补齐 `cockpit` 各视图模式的使用场景，降低值班和接入成本
- [x] 清理 `cockpit` 视图选型文档中的重复口径，确保 runbook 帮助内容可直接引用
- [x] 为 `bos governance cockpit` 增加 `--snapshot` dashboard 样板视图，验证上层真实消费形态
- [x] 为 `bos governance cockpit --snapshot` 增加 `--html` mock 渲染，验证页面层消费同一份真值源
- [x] 为 `bos governance cockpit --snapshot --html` 增加 `--output` 落盘能力，支持分享和演示 mock 页面
- [x] 为 `bos governance cockpit --snapshot --html` 增加 `--bundle-dir` demo 套件导出，生成 `index.html + task page`
- [x] 为 `bos governance cockpit --snapshot --html --bundle-dir` 增加 `--bundle-tasks` 多 task 聚合能力，导出统一 demo 目录页
- [x] 为 multi-task demo bundle 的 `index.html` 增加风险分组与排序，优先暴露高风险 task
- [x] 为 multi-task demo bundle 的 `index.html` 增加 `total / critical / attention / stable` 首页摘要
- [x] 为 multi-task demo bundle 的 `index.html` 增加 `Last Updated / Generated At` 时间元信息
- [x] 为 cockpit HTML demo bundle 增加 `manifest.json` 机器可读导出，降低上层 consumer 对 `index.html` 的耦合
- [x] 为 cockpit HTML demo bundle 的 `manifest.json` 增加 `summary` 摘要，降低上层首页统计成本
- [x] 为 cockpit HTML demo bundle 的 `manifest.json` 增加 `index_page / primary_page / generated_at`，降低上层导航与 freshness 判断成本
- [x] 为 cockpit HTML demo bundle 的 `manifest.json` 增加 `pages` 聚合区，统一上层页面资源消费方式
- [x] 为 cockpit HTML demo bundle 的 `manifest.json` 增加 `site` 区块，统一站点级元信息消费方式
- [x] 为 cockpit HTML demo bundle 的 `manifest.json.tasks[]` 增加 `local_possession / local_command / commands`，统一 demo consumer 与 JSON 控制面语义
- [x] 在 `demos/examples/demos/` 增加最小 manifest consumer，验证上层无需解析 HTML 也能接入 cockpit demo bundle
- [x] 为最小 manifest consumer 增加 `--json` 输出，便于串入其他 demo / automation 流程
- [x] 为最小 manifest consumer 增加 `--task-id` 过滤，支持单 task 级上层消费
- [x] 为最小 manifest consumer 增加 `--html-summary`，验证仅靠 manifest 也能驱动轻量展示面
- [x] 为最小 manifest consumer 增加 `--output`，支持将 `--html-summary` 直接落盘分享
- [x] 为最小 manifest consumer 增加 `local_possession / local_command` 消费，验证 demo consumer 能直接接住本地控制语义
- [x] 在 `demos/tools/` 增加 governance cockpit flow runner，把 bundle → consumer → HTML summary 串成一条 demo 流
- [x] 为 governance cockpit flow runner 增加 `--task-id` 与 `--json`，支持单 task 聚焦与脚本化结构化消费
- [x] 在 `demos/tools/` 增加 governance cockpit demo runner，一把产出 overview / consumer HTML / consumer JSON
- [x] 让 governance cockpit demo runner 复用 manifest consumer 的 `local_possession / local_command` 语义，打通 runner 终端与产物层的本地控制显示
- [x] 将 governance cockpit demo 接入 `demos/tools/run_all_demos.py`，作为统一 demo 套件内置验证 step
- [x] 让 unified demo runner 的 `governance-cockpit` step 守住 `local_possession / local_command` 本地控制语义

## Phase 5 — P1 运行时收束期

- [x] 为 `PossessionSession.runtime_projection()` 升级兼容轨 v2 字段（`hive_id / sovereignty_level / control_plane / controller_* / binding_mode / session_kind`）
- [x] 为附身链路建立 `PossessionBinding / CockpitSession` 统一控制面接口
- [x] 为 `WorkerContext / ExternalAgentOnboarding / ExtensionManifest / PossessionSession` 增加 `NodeRegistrationView` 读模型投影
- [x] 为 `DomainCapabilityCatalog.ExtensionRecord` 增加统一 `node_registration_metadata` 视图，避免上层重复手写字段映射
- [x] 将 `bos possess` 的 `.bos_session` 固定写成 `runtime_projection + updated_at + source` 的兼容轨结构
- [x] 让 `governance cockpit` 从 v2 `.bos_session.runtime_projection` 读取本地附身态，并展示 `hive / sovereignty / controller / workers` 摘要
- [x] 让 `Hatcher / WorkerDispatcher` 优先沿 `controller_session_id / controller_node_id / control_plane` 传播控制链
- [x] 为 `Possession v2 / NodeRegistrationView / cockpit 本地缓存` 补齐契约测试和 CLI 测试

## Phase 6 — 模板孵化期

- [x] 建立 `PrototypeTemplate / RoleTemplate / HiveTemplate` 三层模板契约
- [x] 建立默认模板库与 node assembly 组合 helper
- [x] 建立 `queen_system_v1` 与 `personal/family/member/work hive` 默认模板
- [x] 为模板装配补齐契约测试

## 风险清单

- [x] `RoleRegistry` 已通过统一 `to_assembly_contract()` accessor 收敛数字分身模板与扁平角色格式
- [x] `PossessionManager` 运行态已补齐 formal runtime projection，不再只靠单会话 env 注入
- [x] `bos possess` 已优先消费并持久化 possession runtime projection 到 `.bos_session`
- [x] `governance cockpit` 已开始消费本地 `.bos_session.runtime_projection`
- [x] `governance cockpit` 的 `compact / snapshot / html` 视图已渲染本地附身态
- [x] `governance cockpit` 已为本地附身态补齐 `bos unpossess` 本地控制建议
- [x] `governance cockpit --json --compact` 已将本地附身控制命令并入统一 `commands.all` 聚合面
- [x] `WorkerContext` 已补齐 `governance_status / governance_history / orchestration_goal`，并接通 lineage replay、`NodeAssemblySpec.to_worker_context()`、external onboarding 与 `hatcher` agent_cli 下发链路
- [x] `HiveNode` canonical schema 已建立，`NodeAssemblySpec / WorkerContext / ExternalAgentOnboarding` 已支持向统一节点真值对象投影
- [x] `MemorySovereigntyContext` 已从结果投影推进为最小过滤输入，`StorageService.get_stats(context=...)` 与 `SearchService.search(..., context=...)` 已具备基础主权裁剪能力；剩余第二阶段风险：其余 memory service 读模型仍未统一接入该上下文协议；当前优先候选为 `organs/D-Memory/organs/services/context_sandbox.py` 与 `organs/D-Memory/organs/services/memory_sifter.py`
- [x] extension/catalog 已补齐 `registration_metadata / register_manifest / node_registration_metadata`，不再只剩能力注册视图
- [x] `.bos_session` 已收束为本地驾驶舱缓存真值，不再混合临时字段与旧式会话口径
- [x] `possession_multi_session.py` 已具备 cockpit-controller / worker-session 拓扑绑定与解绑能力；默认附身引擎仍保持单活，但参考实现已为后续扩展保留真值关系
- [x] `Hatcher / agent_cli` 相关既有回归已恢复 `organs.D_Gateway.organs.mcp_server.MCPServerManager` 导出；该阻塞项已解除，但仍保留多会话参考实现为后续扩展准备

## Phase 7 — P3 主权记忆期

- [x] 为 `MemoryManager` 增加主权视图构造器与主权上下文投影
- [x] 为 `MemoryManager` 增加 `runtime / shared / inherited / federated` 视图分组读模型
- [x] 为 `RoleMemoryManager` 增加节点级挂载视图与节点级运行态读模型
- [x] 为 `MemoryManager / RoleMemoryManager` 补齐主权视图契约测试

## Phase 8 — P4 蜂后控制面期

- [x] 建立 `QueenSystem` runtime façade，统一模板库与 lineage 产物
- [x] 让 `QueenSystem` 支持单角色孵化与 hive 默认角色批量孵化
- [x] 为 `QueenSystem` 补齐模板孵化契约测试

## Phase 9 — P5 Operational Rollout

- [x] 让 `QueenSystem` 暴露为 `bos genesis queen` 本地孵化入口
- [x] 为 `bos genesis queen` 补齐 describe / spawn-role / spawn-hive CLI 契约测试

## Phase 10 — P6 Collective Synthesis

- [x] 让 `bos execution synthesize` 暴露为本地结果合成入口
- [x] 为 `bos execution synthesize` 补齐 batch dispatch + synthesis CLI 契约测试
- [x] 为 `SubAgentRunner.run_batch()` 增加 `allowed_keys` 透传支持，打通最小权限上下文链路

## Phase 11 — P7 First Application Role Expansion

- [x] 让 `bos genesis historian` 暴露为个人编年与谱系记录入口
- [x] 为 `bos genesis historian` 补齐 describe / spawn CLI 契约测试

## Phase 12 — P8 Family Sub-Hive Expansion

- [x] 让 `bos genesis member` 暴露为家庭成员子蜂巢入口
- [x] 为 `bos genesis member` 补齐 describe / spawn CLI 契约测试

## Phase 13 — P9 Family Hub Expansion

- [x] 让 `bos genesis family` 暴露为家庭中枢入口
- [x] 为 `bos genesis family` 补齐 describe / spawn CLI 契约测试

## Phase 14 — P10 Personal Hive Expansion

- [x] 让 `bos genesis personal` 暴露为个人主蜂巢入口
- [x] 为 `bos genesis personal` 补齐 describe / spawn CLI 契约测试

## Phase 15 — P11 Hive Template Linkage View

- [x] 让 `bos genesis hive list` 暴露为蜂巢模板联动视图
- [x] 为 `bos genesis hive list` 补齐 list CLI 契约测试

## Phase 16 — P12 Hive Template Overview View

- [x] 让 `bos genesis hive overview` 暴露为蜂巢模板分组总览
- [x] 为 `bos genesis hive overview` 补齐 overview CLI 契约测试

## Phase 17 — P13 Role Template Browser

- [x] 让 `bos genesis role list` 暴露为角色模板浏览入口
- [x] 为 `bos genesis role list` 补齐 list CLI 契约测试

## Phase 18 — P14 Personal-Family Linkage View

- [x] 让 `bos genesis hive linkage` 暴露为个人主蜂巢与家庭中枢联动视图
- [x] 为 `bos genesis hive linkage` 补齐 linkage CLI 契约测试

## Phase 19 — HIVE-CONTINUUM Wave-2 Convergence

- [x] 将 `Project HIVE-CONTINUUM / 蜂巢连续体计划` 吸收到 active program 入口与 next-phase plan
- [x] 为 `release-readiness-checklist.md`、`CONTRIBUTING.md`、`.github/PULL_REQUEST_TEMPLATE.md` 建立 seam-aware review vocabulary
- [x] 为 `Multimodal Surface Mesh × Continuity Plane` 建立第一实施 slice 的 contract/test/run backlog
- [x] 让 active program / release checklist / PR template / architecture workflow 用同一口径分类 `Multimodal Surface Mesh × Continuity Plane` 第一运行时 slice（seam / truth object / owner domain / blast radius）
- [x] 收束 `D-Voice / dashboard / cockpit / MCP` 的 surface ownership、truth boundary 与 blast radius
- [x] 收束 `session_store / session_sync / context_migration / conflict_resolution` 的 continuity contract、scope 与 validation path
- [x] 建立 `Voice Session Particle Registry × Worker Handoff Seam` 的 session-aware queue / dispatch backlog
- [x] 收束 `voice_session_particle_queue / worker_dispatcher` 的 ownership、ephemeral queue boundary 与 validation path
- [x] 将 queued handoff 的 continuity / `PossessionMultiSession` cohort context 投影到 dispatch envelope，并补齐 focused validation
- [x] 打通 `VoiceSessionManager → queue → WorkerDispatcher` 的 live handoff path，并把 queue depth / handoff result 暴露到 session observability
- [x] 为 live voice handoff bootstrap canonical `TaskRecord`，让 dispatch / recovery / future ack 共享 `D-Execution` truth object
- [x] 将 worker execution result 回流到 session observability / continuity snapshot，并与 canonical `TaskRecord` 收敛
- [x] 引入 task-scoped `ResultBus` drain，把真实 worker result event 收敛到 `TaskRecord + last_handoff + continuity snapshot`
- [x] 基于 live dispatch 的 task→worker 绑定自动订阅 `ResultBus` callback，让 completion event 无需手工 converge 即可回流
- [x] 为 dashboard 增加只读 voice session observability surface（`/api/voice/sessions` + `state_update.voice_sessions`），让 operator 能看到 live handoff/completion mirror 而不改变 truth ownership
- [x] 为 callback-driven completion 加入 task-scoped unsubscribe / session reset cleanup，防止 `ResultBus` callback 在长生命周期 runtime 中泄漏
- [x] 将 voice session observability 真正渲染到 dashboard inline panel，并暴露 active callback subscription count 供 operator 观察 callback lifecycle
- [x] 为 federation / legacy 后续 slices 建立 owner domain、success criteria 与 validation plan
  - federation follow-up slice：`D-Governance` + `D-Genesis` bridge，blast radius `family → cluster`，并明确依赖第一运行时 slice 已冻结 continuity vocabulary
  - legacy follow-up slice：`D-Memory`，blast radius `node → family`（`cluster` 需单独审批），并明确沿用第一运行时 slice 的 typed continuity discipline 但不触碰 credential transfer

## 验收原则

- 不把终局愿景误写成当前已完成能力
- 不用大规模重构替代协议收束
- 每个阶段都必须有权威文档、测试策略和 gate 说明
- 每个 HIVE-CONTINUUM 相关阶段都必须回答 impacted seam、truth object、owner domain 与 blast radius

## 🔗 依赖关系

- 上位依赖：`/Volumes/Workspace/SharedBrain/SOUL.md`
- 蓝图依赖：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- 协议依赖：`/Volumes/Workspace/SharedBrain/docs/20-architecture/40-vnext-layer-model.md`、`/Volumes/Workspace/SharedBrain/docs/20-architecture/41-hive-continuum-contract-map.md`
- 实现依赖：`nucleus/interfaces/`、`organs/D-Memory/`、`organs/D-Execution/`、`organs/D-Gateway/`、`organs/D-Voice/`

## ✅ 验证与测试

- 文档结构校验：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/README.md`
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-hive-sovereignty-program/release-readiness-checklist.md`
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- contract / runbook token evidence：
  - `rg -n "default blast radius is \`family\`|default blast radius is \`node\`|TaskRecord|export / restore truth remains in \`D-Memory\`" docs/20-architecture/41-hive-continuum-contract-map.md`
  - `rg -n "Federation / Legacy 后续 slice 预检|test_queen_system.py|MemoryExportRecord|credential transfer" docs/40-operations/hive-sovereignty-runbook.md`
- 协议相关测试：
  - `python3 -m pytest tests/unit/nucleus/ tests/unit/organs/D-Memory/ tests/unit/organs/D-Execution/ -q --override-ini="addopts="`
  - `python3 -m pytest tests/unit/organs/D-Governance/ tests/unit/nucleus/test_dashboard_enhancement.py -q --override-ini="addopts="`

## 📚 文档位置

- 下一阶段计划：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260327-hive-next-phase-plan.md`
- 本任务清单：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`
- 协议目录：`/Volumes/Workspace/SharedBrain/docs/20-architecture/`

## 🔄 如何更新本文件

- 执行状态变化时同步更新对应条目和 `Updated:` 字段。
- 新增工作流或阶段时，优先保持与蓝图、seam 命名和协议命名一致。
- 修改后至少重新运行本文件的 `context_compiler --validate`。
