---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-05-24'
Layer: L1
Domain: docs
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Seam-aware release readiness checklist for Hive Sovereignty and HIVE-CONTINUUM changes before integration or rollout.
Tags:
- release
- readiness
- checklist
- sovereignty
- governance
---

# Hive Sovereignty + HIVE-CONTINUUM Release Readiness Checklist

## 1. 适用范围

本清单适用于以下类型的改动进入共享分支、集成环境或生产发布前的收口检查：

- 主权协议
- 附身 / 驾驶舱 / 群体运行协议
- 角色模板 / 节点装配
- 记忆挂载 / 治理 / 谱系
- 外部 AgentCLI / MCP / A2A 接入协议
- Multimodal Surface Mesh
- Continuity Plane
- Federation & Collective Cognition Plane
- Legacy Continuity Subplane

## 2. Change Classification Gate

- [ ] 标明 impacted layer(s)：`Surface / Coordination / Lifeform / Domain / Kernel / Constitution`
- [ ] 标明 impacted seam(s)：`Multimodal / Continuity / Federation / Legacy / N/A`
- [ ] 如果属于第一运行时 slice，标明 `first runtime slice = Multimodal Surface Mesh × Continuity Plane`
- [ ] 标明 canonical contract / truth object
- [ ] 标明 owner domain
- [ ] 标明 blast radius：`local / device / node / family / cluster`

## 3. Blueprint Gate

- [ ] 关键术语已经在权威文档中冻结
- [ ] 当前阶段能力与终局愿景有清晰边界
- [ ] 新增协议文档已经写明目标、约束、非目标和成功标准

## 4. Architecture Review Gate

- [ ] 没有违反层级依赖方向
- [ ] 没有新增未经批准的新 root runtime domain
- [ ] 没有新增直接跨域硬耦合
- [ ] 新能力优先复用了现有 organs、EventBus、kernel substrate 与接口层
- [ ] 对现有 `docs/archive/root_cleanup_20260428/SOUL.md`、`nucleus/`、`organs/D-*` 的兼容影响已评估
- [ ] 显式回答 `surface != truth`
- [ ] 显式回答 `ingress != ownership`

## 5. HIVE-CONTINUUM Seam Gates

### 5.1 Multimodal Surface Mesh

- [ ] 已标明该改动是 `Perception Surface`、`Observability Surface`、`Sovereign Control Surface` 还是单纯 ingress
- [ ] `D-Voice` / dashboard / cockpit / MCP handlers 没有被提升为隐藏 truth store
- [ ] public surface 能追溯到 canonical owner domain
- [ ] voice session read-only snapshot 至少暴露 `last_particle_id`、`last_intent_stage` 与 `continuity_context`
- [ ] dashboard `Voice Sessions` panel 已能展示 `particle / continuity` 摘要，而不是只显示 queue / task

### 5.2 Continuity Plane

- [ ] session / device / migration / conflict semantics 已明确
- [ ] continuity artifact 为显式 typed object，而不是 undocumented process-local truth
- [ ] integrity / checksum / signature / conflict-resolution 语义已说明
- [ ] 没有使用 silent fallback 掩盖 continuity 失败

### 5.3 First runtime slice — `Multimodal Surface Mesh × Continuity Plane`

- [ ] surface owner（`D-Voice` / `D-Gateway` / `bin/`）与 continuity truth owner（`D-Continuity`）边界已明确
- [ ] canonical continuity truth object 仍收敛到 `SessionState` / `SessionContinuityArtifact` / other typed continuity artifacts；`TaskRecord` 仅作为 live handoff execution truth，而不是 dashboard / cockpit / MCP / queue projection
- [ ] blast radius、success criteria 与 validation evidence 已按该 slice 单独记录
- [ ] focused validation bundle 已冻结到 `tests/unit/test_voice_session_continuity_join.py`、`tests/unit/test_voice_session_manager_context_projection.py` 与 `tests/unit/test_dashboard.py -k "voice_session"`

### 5.4 Federation & Collective Cognition Plane

- [ ] family hive / delegation / deliberation / federated cognition 的 owner domain 已明确
- [ ] federation 建立在 sovereignty / consent / governance scope 之上
- [ ] 没有通过 surface 或共享缓存绕过治理边界
- [ ] follow-up slice 已说明对 `Multimodal Surface Mesh × Continuity Plane` 第一运行时 slice 的依赖关系，且不会改写 `D-Continuity` continuity truth ownership 或 `D-Execution` live handoff execution truth
- [ ] blast radius（默认 `family`，扩展到 `cluster` 的条件）、success criteria 与 validation commands 已冻结

### 5.5 Legacy Continuity Subplane

- [ ] export / transfer / archive / restore 语义已明确
- [ ] continuity transfer 与 credential transfer 已明确分离
- [ ] auditability / policy / reversibility 已明确
- [ ] follow-up slice 已说明如何沿用第一运行时 slice 的 typed continuity discipline，而不把 credential transfer 并入 continuity truth
- [ ] blast radius（默认 `node`，扩展到 `family` / `cluster` 的条件）、success criteria 与 validation commands 已冻结
- [ ] 如果当前只有 contract/token evidence，已写明启动 runtime slice 时必须补齐 `tests/unit/organs/D-Memory/` focused coverage

### 5.6 Follow-up slice — `Federation & Legacy Approval Journey`

- [ ] `DecisionProposalRecord` / `ApprovalRequest` / `ApprovalItem` 与 federation / legacy actions 的关系已冻结
- [ ] `D-Governance` 作为 approval routing / federation owner 与 `D-Memory` 作为 legacy truth owner 的边界已明确
- [ ] `GET /approval/pending`、`GET /approval/pending/{proposal_id}`、`POST /approval/submit` 与 `bos federation approval-*`（当前 CLI command namespace）surfaces 已明确为 ingress/read-model，而不是 truth store，并对 operator 暴露 `requested_by` / `approval_type` / `required_fields` / ownership metadata
- [ ] cluster-scope federation / legacy actions 需要显式 proposal / decision evidence 的规则已写明
- [ ] validation bundle 已冻结到 governance / legacy focused tests 与 current-state packet validation
- [ ] daemon control-plane posture (`gate_mode = opt_in`, `default_behavior_without_envelope = pass_through`, `execution_fallback_mode = explicit_only`) 已冻结，并与 `/health` / `/status` surface 一致

## 6. Implementation Readiness Gate

- [ ] `tasks.md` 已同步当前状态
- [ ] 责任人、影响面、风险点已记录
- [ ] 至少有一个最小 contract test 或明确的测试增补计划
- [ ] 文档入口已建立，不依赖口头约定
- [ ] 如果涉及 `Multimodal Surface Mesh × Continuity Plane` first runtime slice，success criteria、owner domain 与 validation commands 已冻结
- [ ] 如果涉及演示面，已同步 demo / guide / runbook 入口
- [ ] 如果涉及 Governance Cockpit 演示面，已同步 `docs/archive/legacy_20260428/demos/README.md`、`docs/archive/legacy_20260428/demos/tools/DEMO_PACKAGE.md` 与 unified demo runner 入口

## 7. Verification Gate

- [ ] 相关单元测试已通过
- [ ] 相关集成 / demo / journey 测试已通过
- [ ] `ruff check . 2>&1 | grep -v E902` 已通过
- [ ] `python3 bin/metadata_audit.py --strict` 已通过
- [ ] 相关 `context_compiler --validate` 已通过
- [ ] 剩余风险和未覆盖面已明确记录
- [ ] 如果涉及 Governance Cockpit 演示面，已验证 `python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list` 与 `python docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit`
- [ ] 如果涉及第一运行时 slice，已验证 `python3 -m pytest tests/unit/test_voice_session_continuity_join.py tests/unit/test_voice_session_manager_context_projection.py -q --override-ini="addopts=" --timeout=60`
- [ ] 如果涉及 dashboard observability surface，已验证 `python3 -m pytest tests/unit/test_dashboard.py -q --override-ini="addopts=" --timeout=60 -k "voice_session"`

## 8. Operational Readiness Gate

- [ ] 已定义降级路径
- [ ] 已定义冻结 / 回收或回滚路径
- [ ] 已补齐监控 / 审计 / 运行手册
- [ ] 新协议字段在日志、事件或上下文文件中可见
- [ ] operator / on-call 能根据 gate 结论快速定位 impacted seam 和 truth object

## 9. 发布结论

### 发布建议

Blocked — integration-candidate only

### 风险接受记录

- 风险摘要：未授予风险接受；发布阻塞，直到剩余 gate 证据补齐。
- 接受人：N/A — release blocked pending gate closure
- 观察窗口：N/A — no release window opens before gate closure
- 回滚触发条件：如果误触发外部 rollout，立即 freeze / downgrade，并按 runbook 执行回滚。

### 最终签字

- Prime / Product Sovereign: Pending — blocked until release evidence closes
- Chief Architect: Pending — blocked until release evidence closes
- Governance Owner: Pending — blocked until release evidence closes
- Operations Owner: Pending — blocked until release evidence closes

## 🗺️ 位置与职责

本文件是当前 active packet 的发布准备入口，用于在进入集成、演示或 rollout 前确认 ecosystem control plane program 及其承接的 Hive Sovereignty / HIVE-CONTINUUM 协议、实现、测试、seam classification 与运行手册已收口。

## 📁 路由表

- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 历史 HIVE-CONTINUUM 入口：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 冻结术语：`docs/99-internal/05-wip/active/glossary.md`
- 季度复盘模板：`docs/99-internal/05-wip/active/quarterly-review-template.md`
- HIVE-CONTINUUM contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`
- Demo 总览：`docs/archive/legacy_20260428/demos/README.md`
- Demo 包说明：`docs/archive/legacy_20260428/demos/tools/DEMO_PACKAGE.md`

## ✍️ 操作规范

- 发布前先用此清单复核，而不是只看代码是否已提交。
- 若某项只能“部分满足”，必须在风险接受记录里写明原因。
- 与 demo、runbook、audit 相关的变更，应优先确认文档入口和验证入口。
- 若改动触及 HIVE-CONTINUUM seams，必须先完成 Change Classification Gate，再进入其余 gates。

## 🔗 依赖关系

- 依赖 `docs/archive/root_cleanup_20260428/SOUL.md`、`nucleus/`、`organs/D-*`、`docs/40-operations/`
- 依赖蓝图、contract map、任务清单、验证结果与运行手册的一致性
- 与 `governance cockpit` 演示面强相关时，依赖 `docs/archive/legacy_20260428/demos/README.md` 和 `run_all_demos.py`

## ✅ 验证与测试

- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/release-readiness-checklist.md`
- `python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- `python3 -m pytest tests/integration/test_e2e_pipeline.py -q --override-ini="addopts=" --timeout=60 --tb=short -k "test_full_pipeline_possess_classify_swarm_aggregate"`
- `python3 -m pytest tests/integration/test_acceptance_matrix.py -q --override-ini="addopts=" --timeout=60 --tb=short -k "test_ac3_mcp_server_health or test_ac4_cross_process_result_posting or test_ac5_worker_context_serialization or test_ac6_result_aggregator_markdown"`
- `python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
- `ruff check . 2>&1 | grep -v E902`
- `python3 bin/metadata_audit.py --strict`

## 📚 文档位置

- 当前清单：本文件
- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 历史 HIVE-CONTINUUM 入口：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 冻结术语：`docs/99-internal/05-wip/active/glossary.md`
- Demo 总览：`docs/archive/legacy_20260428/demos/README.md`
- Demo 包说明：`docs/archive/legacy_20260428/demos/tools/DEMO_PACKAGE.md`
- contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`

## 🔄 如何更新本文件

- 每次完成一个发布阶段后，先更新勾选状态，再更新风险接受记录。
- 若新增协议字段、seam、truth object 或演示入口，必须同步更新路由表和验证项。
- 修改后运行 `context_compiler --validate` 确认导航结构仍然有效。
