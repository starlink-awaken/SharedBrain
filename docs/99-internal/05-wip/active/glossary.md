---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-24'
Layer: L1
Domain: docs
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Frozen terminology for the Hive Sovereignty program.
Tags:
- glossary
- sovereignty
- hive
- terminology
---

# Hive Sovereignty Glossary

## 🗺️ 位置与职责

本文件冻结当前 active packet 复用的 Hive Sovereignty / HIVE-CONTINUUM 关键术语，保证 PR、CI、release checklist 和实现讨论使用同一套对象名与治理动作词汇。

## 📁 路由表

- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- 季度复盘模板：`docs/99-internal/05-wip/active/quarterly-review-template.md`
- contract map：`docs/20-architecture/41-hive-continuum-contract-map.md`

## ✍️ 操作规范

- 新术语进入实现、PR 模板或 release gate 前，先在此处冻结名称与语义。
- 术语定义优先描述 truth object、owner domain 或治理语义，不写成 UI / surface 口号。
- 若术语发生语义收缩或扩展，必须同步更新 checklist / active program。

## 🔗 依赖关系

- 依赖 `docs/20-architecture/41-hive-continuum-contract-map.md`
- 依赖 `docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 依赖 `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/glossary.md
```

## 📚 文档位置

- 当前术语表：本文件
- 发布准备：`docs/99-internal/05-wip/active/release-readiness-checklist.md`
- 当前 active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 新增术语时同步更新路由表与关联 gate 文档。
- 若术语进入正式治理动作或 validation commands，先在本文件冻结后再改实现文档。
- 修改后运行 `context_compiler --validate` 确认导航结构仍有效。

## 1. Node Identity

最小共享身份面，用于把附身会话、worker、未来节点实例统一到同一条身份语义上。

关键字段：

- `node_id`
- `role_id`
- `owner_id`
- `parent_node_id`
- `run_mode`
- `risk_tier`
- `governance_scope`

## 2. Cockpit Mode

一种特殊的附身模式。用户通过高权限附身代理进入系统，并以“驾驶舱”视角控制群体模式下的 worker 与外部执行体。

关键字段：

- `cockpit_mode`
- `control_plane=cockpit`
- `controller_session_id`
- `controller_node_id`

## 3. External Onboarding

外部执行体进入 SharedBrain 时所接收的统一 bootstrap 载荷。

适用对象：

- AgentCLI
- MCP
- A2A

关键字段：

- `onboarding_channel`
- `onboarding_target`
- `onboarding_payload`

## 4. Collective Orchestration

群体运行时的统一编排载荷，用于描述一个 worker 为什么被调度、要完成什么目标、由谁控制、受什么边界约束。

关键字段：

- `orchestration_id`
- `orchestration_target`
- `orchestration_payload`

## 5. Memory Mount

节点可见记忆的挂载视图，而不是原始全量复制。

当前标准强调：

- 默认使用 `view`
- 通过 `mount_id` 表达可见资源
- 可分为 `root/shared/domain/federated/runtime`

## 6. Node Assembly

把角色模板、人格、技能、工具、记忆挂载、治理默认值收敛成一个可实例化的节点规格。

当前标准对象：

- `NodeAssemblySpec`

## 7. Lineage Record

节点的谱系记录，描述它从哪里来、由谁创建、用了哪个模板、当前治理状态是什么。

当前标准对象：

- `LineageRecord`
- `GovernanceState`
- `GovernanceEvent`

## 8. Governance Actions

对节点实施的治理动作。当前第一阶段支持：

- `FREEZE`
- `DOWNGRADE`
- `RECLAIM`
- `RESTORE`

## 9. Hive

逻辑上的主权与资源边界单元，用来承载一组相关节点及其共享规则、共享记忆和治理域。

当前常见示例：

- `cockpit`
- `work-hive`
- `family-hive`

## 10. Compatibility Track

兼容轨，指在不推翻现有 B-OS 架构的前提下，通过 contract、adapter 和渐进式字段扩展，把现有实现收束到新的统一对象模型下。

## 11. Blast Radius

描述某个动作影响面的标准分级，而不是 UI 标签。

当前冻结取值：

- `local`
- `device`
- `node`
- `family`
- `cluster`

其中：

- `family` 表示仍在家族蜂巢治理边界内
- `cluster` 表示跨 hive 或更宽的联邦治理范围，必须绑定显式 approval / governance evidence

## 12. Approval Proposal Record

控制面要求人工或治理确认时产生的显式提案真相对象，而不是 surface 上的一次提示框。

当前关联对象：

- `DecisionProposalRecord`
- `DecisionRecord`
- `ApprovalRequest`
- `ApprovalItem`

语义要求：

- proposal / decision 必须可追溯
- CLI / daemon / dashboard 只暴露 ingress 或 read-model
- proposal truth 不得退化为隐藏布尔值或临时缓存
- operator-facing proposal read surfaces 应显式暴露 `requested_by`、`approval_type`、`required_fields` 与 ownership metadata

## 13. Approval Journey

从 `approval_required` 到 operator 决策回写的完整控制面路径。

当前典型路径：

1. runtime action 触发 `approval_required`
2. control plane 写入 `DecisionProposalRecord`
3. operator 通过 `GET /approval/pending` 或 `bos federation approval-pending` 读取 proposal projection（CLI 命名仍保留在 `federation` namespace 下，但 surface 不是 federation-only）
4. operator 通过 `POST /approval/submit` 或 `bos federation approval-submit` 回写决策；该 CLI write surface 同时覆盖 federation 与 legacy continuity proposals
5. `D-Governance` approval routing 更新 proposal / decision state；approval queue 只保留 user-facing projection

## 14. Control-Plane Posture

当前 daemon control plane 的冻结姿态：

1. `gate_mode = opt_in`
2. `scope = bos://execution/*`
3. `default_behavior_without_envelope = pass_through`
4. `execution_fallback_mode = explicit_only`
5. allowlisted fallback URI = `bos://execution/swarm/governance_action`

它是 operator-facing posture surface，不是新的 truth store；`surface != truth` 仍然成立。
