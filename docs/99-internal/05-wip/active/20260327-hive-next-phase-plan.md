---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-04-02'
Layer: L1
Domain: docs
Authority: docs/25-implementation/active/README.md
Summary: Blueprint, strategy, tactics, and execution plan for the HIVE-CONTINUUM convergence phase.
Tags:
- hive
- hive-continuum
- next-phase
- blueprint
- strategy
- tactics
- execution
---

# Hive Next Phase Plan — HIVE-CONTINUUM

## 🗺️ 位置与职责

本文件把下一阶段工作拆成四层：

- 蓝图：HIVE-CONTINUUM 要冻结哪些对象、边界与评审词汇
- 战略：按什么顺序把架构命名收束为可执行 active program
- 战术：四个 seams 各自怎样切成可执行工作包
- 执行：落到什么文档、什么 gate、什么验证命令

## 📁 路由表

- 形式分层：`docs/20-architecture/40-vnext-layer-model.md`
- contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`
- 扩展 ADR：`docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md`
- 当前 active docs：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 冻结术语：`docs/99-internal/05-wip/active/glossary.md`
- 季度复盘模板：`docs/99-internal/05-wip/active/quarterly-review-template.md`

## ✍️ 操作规范

- 先守住物理依赖律，再增加 wave-2 seam 语义
- 先收束 truth object / owner domain / blast radius，再扩 surface
- 先让 public docs、active program、PR/CI gates 说同一套话，再启动 runtime slice
- 与现有 `SOUL / nucleus / organs` 冲突时，优先融合，不另起一套平行系统
- `surface != truth`、`ingress != ownership`、`continuity != silent fallback` 是硬门禁

## 🔗 依赖关系

- 依赖于 `SOUL.md`
- 依赖于 `docs/20-architecture/40-vnext-layer-model.md`
- 依赖于 `docs/20-architecture/41-hive-continuum-contract-map.md`
- 依赖于 `docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md`
- 依赖于 `docs/99-internal/05-wip/active/release-readiness-checklist.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/release-readiness-checklist.md
```

## 📚 文档位置

- [20260327-hive-next-phase-plan.md](20260327-hive-next-phase-plan.md) — HIVE-CONTINUUM 下一阶段完整拆解

## 🔄 如何更新本文件

- 当 seam、first slice 或 gate vocabulary 变化时，同步更新 active program、任务清单与发布准备
- 当新增阶段入口时先更新本文件，再补相关 contract / tests / CLI
- 每次修改后更新 `Updated:` 字段

## 1. 蓝图

### 1.1 目标

下一阶段不再只做架构命名，而是把 HIVE-CONTINUUM 长成一个可直接执行的 active program。

### 1.2 需要冻结的对象

- `MultimodalSurfaceMesh`
- `ContinuityPlane`
- `FederationPlane`
- `LegacyContinuitySubplane`
- `TruthObject`
- `OwnerDomain`
- `BlastRadius`
- `ValidationEvidence`
- `FirstRuntimeSlice`

### 1.3 需要维持的一致性

- `SOUL` 继续作为唯一宪法
- `organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore` 继续作为唯一物理依赖律
- `dashboard` 继续指 observability surface，`cockpit` 继续指 sovereign control surface
- federation 必须建立在 sovereignty / consent / governance scope 之上
- legacy continuity 必须与 credential transfer 分离

## 2. 战略

### 2.1 优先级顺序

1. public / canonical entrypoint convergence
2. active implementation program convergence
3. seam-aware governance / PR / CI gates
4. runtime backlog split
5. first implementation slice kickoff

### 2.2 阶段目标

- 让 README、ARCHITECTURE、40/41、ADR-021、active program 使用同一套 seams
- 让 PR、review、CI 都能回答 layer / seam / truth object / blast radius
- 让 active backlog 不再停留在抽象 nouns，而是拆成 runtime slices
- 让 first slice 在执行前就具备成功标准、验证命令与 owner domain

### 2.3 成功标准

- 能快速判断任意改动触及哪个 seam、哪个 truth object、哪个 owner domain
- 能让 active program、release checklist、PR template、workflow 复用同一套 vocabulary
- 能在不新增 root runtime domain 的前提下，为第一实施 slice 开工

## 3. 战术

### 3.1 Multimodal Surface Mesh

先收束以下分类，而不是继续增加 surface 数量：

- `Perception Surface` — `D-Voice`
- `Observability Surface` — dashboard
- `Sovereign Control Surface` — cockpit / control-plane projection
- `MCP Surface` — 只做 ingress，不做 truth store

### 3.2 Continuity Plane

先把以下对象变成显式、可验证的 continuity artifacts：

- session persistence
- device registry / sync
- migration manifest / bundle / integrity
- conflict record / resolution strategy

要求：

- state scope 明确：local / device / node / family / cluster
- 不允许 undocumented process-local truth
- 不允许 silent fallback 掩盖 continuity 失败

### 3.3 Federation & Collective Cognition Plane

先保持 sovereignty-first，再扩 federation：

- family hive membership
- delegation / revoke
- deliberation / collective inference
- queen / assembly 对 federated ownership 的桥接
- owner domain：`D-Governance` 持有 `FamilyHiveNode`、`DeliberationSession`、`Proposal`、`Vote`、`DeliberationOutcome`；`D-Genesis` 只保留 queen / assembly bootstrap bridge
- blast radius：默认 `family`；只有跨 family hive 的 deliberation / federation 才升级到 `cluster`
- 与第一运行时 slice 的关系：建立在 `Multimodal Surface Mesh × Continuity Plane` 已冻结的 continuity vocabulary 之上，消费 `D-Continuity` 的 typed continuity artifacts，并保持 live handoff execution truth（`TaskRecord`）仍由 `D-Execution` 持有
- success criteria：
  - family membership / delegation / deliberation / federation 都能回溯到 canonical owner domain 与 BOS-URI surface
  - sovereignty / consent / governance scope 在任何 `family` / `cluster` 级动作前都已显式声明
  - validation evidence 在 runtime work 开始前已冻结，不依赖口头假设
- validation plan：
  - `python3 -m pytest tests/unit/organs/D-Genesis/test_queen_system.py -q --override-ini="addopts="`
  - `rg -n "class FamilyHiveNode|class DeliberationSession|bos://hive/members|bos://hive/delegate|bos://hive/revoke|bos://hive/deliberate|bos://hive/federate|bos://hive/insights" organs/D-Governance/organs/governance/family_hive.py organs/D-Governance/organs/governance/collective_mind.py organs/D-Genesis/organs/queen_system.py`
  - `rg -n "FamilyHiveNode|DeliberationSession|DecisionProposalRecord|default blast radius is \`family\`" docs/20-architecture/41-hive-continuum-contract-map.md`

### 3.4 Legacy Continuity Subplane

重点不是扩大 transfer 能力，而是先冻结边界：

- continuity transfer
- archive / restore
- policy / audit
- credential-transfer exclusion
- owner domain：`D-Memory` 持有 `MemoryExportRecord` 与 export / transfer / archive / restore 语义；credential transfer 明确不在该 slice 内
- blast radius：默认 `node`；governed transfer / restore 可扩大到 `family`；`cluster` 级 archive / restore 需要单独治理审批
- 与第一运行时 slice 的关系：沿用 `Multimodal Surface Mesh × Continuity Plane` 的 typed continuity artifact discipline，但不重写 `D-Continuity` continuity truth ownership，也不把 credential transfer 并入 continuity truth
- success criteria：
  - export / transfer / archive / restore 语义显式、可审计、可回滚
  - credential transfer 继续被排除在 continuity slice 之外
  - validation evidence 在 runtime work 开始前已冻结，并写明 `D-Memory` focused tests 的增补要求
- validation plan：
  - `rg -n "class MemoryExportRecord|class IdentityTransferPackage|class EternalArchive|bos://memory/export|bos://memory/transfer|bos://memory/archive|bos://memory/restore" organs/D-Memory/organs/legacy_keeper.py`
  - `rg -n "MemoryExportRecord|default blast radius is \`node\`|continuity is transferable; credentials are not" docs/20-architecture/41-hive-continuum-contract-map.md`
  - runtime kickoff 前补齐 `tests/unit/organs/D-Memory/` 下针对 `legacy_keeper.py` 的 focused unit coverage

### 3.5 Active Program Integration

执行层必须统一回写到当前 active path：

- `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- `docs/99-internal/05-wip/active/release-readiness-checklist.md`
- `docs/99-internal/05-wip/active/glossary.md`
- `docs/99-internal/05-wip/active/quarterly-review-template.md`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `.github/workflows/architecture-governance.yml`

## 4. 执行

### 4.1 推荐实施顺序

1. 先对齐 README / active program / gate vocabulary
2. 再把 HIVE-CONTINUUM 写进 next-phase plan / readiness checklist / PR template / workflow
3. 再拆 runtime slices
4. 再启动第一实施 slice
5. 最后继续 federation / legacy deeper runtime work

### 4.2 第一实施 slice

推荐第一 slice：

`Multimodal Surface Mesh × Continuity Plane`

- truth objects: `D-Continuity` typed continuity artifacts such as `SessionState`, `SessionContinuityArtifact`, `SessionContinuityProjection`, `MigrationManifest`, and `ConflictRecord`; live handoff execution continues to use `TaskRecord` in `D-Execution`
- owner domain: `D-Continuity` owns canonical continuity truth; `D-Execution` retains live task dispatch truth; `D-Voice` / `D-Gateway` / `bin/` remain surface owners only
- blast radius: every first-slice change must classify one of `local / device / node / family / cluster`; anything wider than `node` needs an explicit seam-review reason
- seam rules: `surface != truth`, `ingress != ownership`, `continuity != silent fallback`

成功标准：

- voice / dashboard / cockpit / MCP surfaces 明确区分 perception / observability / sovereign control / ingress
- continuity truth object、owner domain 与 blast radius 可追踪
- `D-Continuity` 作为 continuity truth owner 可定位，`D-Execution` 作为 live handoff execution truth owner 可定位，`D-Voice` / `D-Gateway` / `bin/` 继续只承担 surface ownership
- next-phase plan、release checklist、PR 模板、CI workflow 都用同一套 seam / truth object / owner domain / blast radius vocabulary 表达这一 slice 的影响面
- 验证命令在文档中明确，后续实现可以直接照表执行
- voice session read-only snapshot 已显式暴露 `last_particle_id`、`last_intent_stage`、`continuity_context`
- dashboard `Voice Sessions` panel 已能展示 `particle / continuity` 摘要，而不是把 observability 压缩成 queue-only 视图

当前基线（2026-03-29）：

- `D-Voice` 已完成 transcript-only response fallback，避免 voice turn 因缺少 `response_text` 落入 `ERROR`
- `D-Voice` 已收口 ResultBus callback 边界：runtime 错误隔离，编程级 callback bug 上浮
- `D-Voice` 已兼容 digestor particle 的 `stage` 同时支持 enum-like `.value` 与 plain string
- `get_session_info()` / voice session snapshot 已对 operator 暴露 `last_particle_id`、`last_intent_stage`、`continuity_context`
- dashboard `Voice Sessions` panel 已消费 voice snapshot 并展示 `particle / continuity` 摘要
- focused validation bundle：
  - `python3 -m pytest tests/unit/test_voice_session_continuity_join.py tests/unit/test_voice_session_manager_context_projection.py -q --override-ini="addopts=" --timeout=60`
  - `python3 -m pytest tests/unit/test_dashboard.py -q --override-ini="addopts=" --timeout=60 -k "voice_session"`
  - `tests/unit/test_voice_session_continuity_join.py`
  - `tests/unit/test_voice_session_manager_context_projection.py`
  - `tests/unit/test_dashboard.py`
  - contract vocabulary: `last_particle_id`, `continuity_context`, `particle / continuity`, `ResultBus callback`

### 4.3 当前冻结的 follow-up slice

当前推荐的下一条 runtime slice：

`Federation & Legacy Approval Journey`

- truth objects: `DecisionProposalRecord` / `DecisionRecord`、`ApprovalRequest` / `Decision`、`ApprovalItem`、`FamilyHiveNode` / `DeliberationSession` / `Proposal` / `Vote` / `DeliberationOutcome`、`MemoryExportRecord` / `IdentityTransferPackage` / `EternalArchive`
- owner domain: `D-Governance` 持有 approval routing、approval queue 与 federation semantics；`D-Memory` 持有 legacy export / transfer / archive / restore truth；CLI / daemon / dashboard / MCP 继续只做 ingress 或 read-model
- blast radius: 默认 `family`；只要升级到 `cluster`，就必须显式携带 governance scope、approval proposal / decision evidence 与 operator-visible receipt
- seam rules: `surface != truth`、`ingress != ownership`、`approval surface != approval truth`、`legacy continuity != credential transfer`

成功标准：

- cluster-scope `bos://hive/federate/*` 动作会稳定产出 `approval_required` 与可追踪 proposal truth
- `GET /approval/pending`、`GET /approval/pending/{proposal_id}`、`POST /approval/submit` 与 `bos federation approval-*` surfaces 共同收敛到同一条 approval journey
- `bos://memory/export|transfer|archive|restore` 的 blast radius / governance gate 与 `D-Memory` policy 语义保持一致
- federation / legacy follow-up work 只消费 `D-Continuity` continuity artifacts，不回退成 `surface-owned` 状态
- packet docs、active glossary 与 release checklist 对该 slice 使用同一套 owner domain / truth object / blast radius 词汇

validation plan：

- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/41-hive-continuum-contract-map.md`
- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/release-readiness-checklist.md`
- `python3 -m pytest tests/unit/bin/test_governance_hive_cli.py tests/unit/bin/test_memory_legacy_cli.py tests/unit/organs/D-Governance/test_uri_registrar.py tests/unit/organs/D-Memory/test_memory_uri_registrar.py tests/unit/organs/D-Memory/test_legacy_keeper.py -q --timeout=60 --override-ini="addopts=" --tb=no`
- `python3 -m pytest tests/integration/test_hive_cross_plane_voice_journey.py -q --timeout=60 --override-ini="addopts=" --tb=no`

### 4.3.1 当前深度架构评审结论（路线图优先）

本轮深度 review 的结论不是“重做架构”，而是：

- **物理分层仍然成立**：`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore` 仍然是可信的主骨架，`BaseMembrane` / `bos://` 模式也仍是有效约束。
- **主要问题集中在语义-物理映射、治理边界和控制面脆弱点**，而不是整套体系失效。
- **当前最危险的不是抽象概念不足，而是路径漂移、边界阴影层和 silent fallback 继续积累。**

已核实的关键问题：

<<<<<<< Updated upstream
- `docs/20-architecture/41-hive-continuum-contract-map.md` 需要与当前分类后的 `D-Governance` 物理结构保持同步；`docs/20-architecture/42-semantic-physical-mapping-matrix.md` 已经对齐当前路径，并继续作为更严格的 semantic mapping guardrail。
- `GovernanceEngine` 的 canonical implementation 位于 `organs/D-Governance/organs/governance/governance_engine.py`；任何重新引用已移除的浅层模块路径（例如 `organs.D_Governance.organs.governance_engine`）都应被视为 stale import regression，而不是新的 truth seam。
- approval journey 目前同时横跨：
  - `organs/D-Governance/organs/voting/approval_router.py`
  - `organs/D-Governance/organs/governance/routes/approval.py`
  但 reviewers 仍需持续守住 `surface / truth` 边界，避免 ingress route 重新长成 shadow owner。
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py` 仍保留基于错误字符串触发的 `_fallback_execution_dispatch()`；这会掩盖真正的 route registration 问题。
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py` 仍是 `_control_plane` envelope 驱动的 **opt-in gate**；这说明 execution governance 仍偏向“可选治理”，而不是“默认显式声明”。
- `nucleus/Z-Microkernel/organs/meta_protocol/service.py` 与 `nucleus/Z-Microkernel/gateways/uri_router.py` 仍直接引用 organ 实现，kernel / contract / organ implementation 边界还不够干净。
- `organs/D-Genesis/organs/phagocyte.py` 暴露过 syntax-level import reachability regression；这类问题必须作为 P0 hygiene failure 处理并纳入 focused validation。

当前验证证据：

- `python3 bin/metadata_audit.py --strict` 当前返回 **0 个 topology violations**，说明 semantic mapping registry 与现状已经重新对齐；当前主要风险集中在 contract-map narrative drift、fallback posture 和 stale implementation imports。
=======
- `docs/20-architecture/41-hive-continuum-contract-map.md` 与 `docs/20-architecture/42-semantic-physical-mapping-matrix.md` 仍保留旧的 `D-Governance` 浅层路径，未跟上当前物理结构：
  - `organs/D-Governance/organs/family_hive.py`
  - `organs/D-Governance/organs/collective_mind.py`
  - `organs/D-Governance/organs/approval_router.py`
  - `organs/D-Governance/organs/approval_queue.py`
  - `organs/D-Governance/organs/uri_registrar.py`
- `organs/D-Governance/organs/__init__.py` 仍从 `.governance.governance_engine` 导入 `GovernanceEngine`，但实际实现位于 `organs/D-Governance/organs/governance/core/governance_engine.py`，说明治理域导出路径本身存在漂移。
- approval journey 目前同时横跨：
  - `organs/D-Governance/organs/voting/approval_router.py`
  - `organs/D-Governance/organs/governance/routes/approval.py`
  但 `surface / truth` 边界尚未在 contract docs 中冻结，容易形成 shadow ownership。
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py` 仍保留基于错误字符串触发的 `_fallback_execution_dispatch()`；这会掩盖真正的 route registration 问题。
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py` 仍是 `_control_plane` envelope 驱动的 **opt-in gate**；这说明 execution governance 仍偏向“可选治理”，而不是“默认显式声明”。
- `nucleus/Z-Microkernel/organs/meta_protocol/service.py` 与 `nucleus/Z-Microkernel/gateways/uri_router.py` 仍直接引用 organ 实现，kernel / contract / organ implementation 边界还不够干净。
- `organs/D-Genesis/organs/phagocyte.py` 目前存在损坏的 `try/import` 结构，说明 scenario closure 之外仍有 import reachability 漏洞。

当前验证证据：

- `python3 bin/metadata_audit.py --strict` 当前返回 **10 个 topology violations**
  - 2 个 cross-organ imports
  - 8 个 semantic mapping registry path failures
>>>>>>> Stashed changes
- `.github/workflows/architecture-governance.yml` 当前会校验 active docs 与若干 anchor tests，但**不会**执行 `python3 bin/metadata_audit.py --strict`，因此语义映射漂移还没有成为 release gate 的硬阻断条件。

因此，本计划对 follow-up slice 的解释需要调整为：

- `Federation & Legacy Approval Journey` 仍然是合理的下一条 slice
- **但在扩这条 slice 之前，必须先完成一轮 architecture coherence hardening**
- 否则 federation / approval / legacy 的语义只会继续叠加在一个已经发生路径漂移和边界阴影的控制面上

### 4.3.2 路线图优先的整改顺序

#### P0 — 先恢复架构一致性，再扩 runtime slice

目标：把“文档宣称的系统”重新对齐到“当前真实存在的系统”。

<<<<<<< Updated upstream
1. 保持 `41-hive-continuum-contract-map.md` 与 `42-semantic-physical-mapping-matrix.md` 同步对齐当前分类后的 `D-Governance` 路径；其中 `42` 继续作为 registry guardrail，`41` 负责冻结 seam 叙事与 ownership boundary。
=======
1. 修正 `41-hive-continuum-contract-map.md` 与 `42-semantic-physical-mapping-matrix.md` 中全部 `D-Governance` 失效路径。
>>>>>>> Stashed changes
2. 在 `41-hive-continuum-contract-map.md` 中显式冻结 approval boundary：
   - `voting/approval_router.py` 是 domain truth / lifecycle router
   - `governance/routes/approval.py` 是 URI surface / ingress router
   - surface router 不得制造平行 truth object
3. 为 architecture docs 增加 **path existence validation**（可并入 `context_compiler.py` 或同级 validator），避免下次重构再次产生 phantom paths。
4. 把 `python3 bin/metadata_audit.py --strict` 接入 `.github/workflows/architecture-governance.yml`，让 semantic mapping drift 成为真正的 gate，而不是报告型提醒。
<<<<<<< Updated upstream
5. 修复 stale implementation imports 与 import reachability 的硬故障：
   - `MetaProtocolService` / focused governance tests 等调用方应指向 `organs/D-Governance/organs/governance/governance_engine.py`（或 package-level re-export），而不是已移除的浅层模块路径
   - `organs/D-Genesis/organs/phagocyte.py` 必须保持可解析、可导入，并纳入 focused validation
=======
5. 修复导出路径 / import reachability 的硬故障：
   - `organs/D-Governance/organs/__init__.py` 与 `governance/core/governance_engine.py` 的导出路径收敛
   - `organs/D-Genesis/organs/phagocyte.py` 的损坏 import 结构修复
>>>>>>> Stashed changes

#### P1 — 控制面硬化，去掉 silent fallback 思维

目标：让 runtime / control-plane 更像“显式系统”，而不是“靠回退链路维持表面可用”。

1. 收敛 `rpc_dispatcher.py` 的 fallback dispatch 链：
   - 不再依赖错误字符串决定是否直接走 `_fallback_execution_dispatch()`
   - route 未注册时要给出显式 telemetry 和可审计失败路径
2. 给 daemon startup 增加 required/optional organ 分类与 startup health verification。
3. 让 worker / swarm 健康状态进入 daemon health 语义，而不是只看 API 进程活着。
4. 将 execution governance 的默认姿态升级为一个**显式设计决策**：
   - 如果继续保留 opt-in gate，就要把原因、适用面和风险写进 contract docs
   - 如果转向 default-deny，则必须先冻结 CLI / daemon / approval token 契约，不能直接翻转行为

#### P2 — 收束 kernel / governance / seam ownership

目标：让“谁是 contract owner、谁是 runtime owner、谁只是 surface”重新清晰。

1. 把 `Z-Microkernel` 对 governance / immunity organ 实现的直接依赖，逐步抽到 contracts / registries / boot-time registration。
2. 冻结 `governance/routes/*` 的定位：
   - 要么承认其是纯 surface layer，并统一命名
   - 要么减少影子 router，避免路由层变成 shadow owner
3. 如果保留两个 `ApprovalRouter` 语义层，至少要给 surface 版本改名，避免 reviewer / maintainer / importer 混淆。
4. 把已接受的 inter-organ seams（例如 shared service seam）登记到 canonical review material，而不是只散落在各域 `AGENTS.md`。

#### P3 — 再推进 scenario closure 与 release gating

目标：在保持语义一致性的前提下，补齐真正能穿透控制面的验证证据。

1. 为 approval / federation / legacy continuity 补齐 daemon → BOS-URI → governance queue / memory truth 的穿透式 anchor。
2. 让 collection failures、semantic mapping drift、topology regressions 进入 CI blocking 条件，而不是仅作为 advisory。
3. 只有在 P0 完成、P1 关键项冻结后，再继续把 `Federation & Legacy Approval Journey` 深入推进为更重的 runtime implementation wave。

#### 进入条件（更新后的解释）

从现在开始，`Federation & Legacy Approval Journey` 的开工条件不再只是“有 slice 定义”，而是：

- `41` / `42` 与当前治理物理结构重新对齐
- approval journey 的 `surface != truth` 边界被文档冻结
- `metadata_audit --strict` 成为真实 gate 或已有等价 blocking mechanism
- control-plane fallback / gate posture 已经明确写入 active program，而不是停留在实现细节里

### 4.4 文档落点

执行时所有新内容都应该优先回写到：

- `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- `docs/99-internal/05-wip/active/release-readiness-checklist.md`
- `docs/99-internal/05-wip/active/glossary.md`
- `docs/99-internal/05-wip/active/quarterly-review-template.md`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `.github/workflows/architecture-governance.yml`

### 4.5 验证方式

每一阶段都要验证：

- 文档是否通过 `context_compiler --validate`
- 对 first runtime slice planning docs，warning-safe 校验会提醒缺失的 `truth objects:` / `owner domain:` / `blast radius:` freeze
- 相关 contract / truth object / owner domain 是否一致
- CLI / tests / docs / PR template / workflow 是否描述同一件事
- 是否显式回答 `surface != truth`

## 5. Gaps / Assumptions

- 这份计划是实施前准备，不是 runtime implementation 本身。
- 当前 active path 继续复用 Hive Sovereignty Program，不引入新的并行 program 路径。
- federation / legacy deeper runtime work 仍排在 first slice 之后。
- `docs/25-implementation/digital-twin-evolution-roadmap.md` 不在本轮范围内。
