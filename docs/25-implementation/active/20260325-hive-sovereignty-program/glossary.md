---
Type: Glossary
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-25'
Authority: docs/90-internal/governance/rfc/RFC-2026-005-Hive-Sovereignty-Operating-Model.md
Summary: Frozen terminology for the Hive Sovereignty program.
Tags:
- glossary
- sovereignty
- hive
- terminology
---

# Hive Sovereignty Glossary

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
