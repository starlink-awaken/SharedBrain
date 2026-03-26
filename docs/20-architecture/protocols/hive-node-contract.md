---
Type: Protocol
Layer: L1
Domain: docs
Status: ACTIVE
Updated: '2026-03-26'
Authority: docs/AGENTS.md
Summary: Canonical HiveNode truth object and NodeRegistrationView compatibility read model.
Tags:
- hive-node
- node-registration
- contracts
- compatibility
---

# HiveNode Contract

## 🗺️ 位置与职责

本文件定义兼容轨上的 `HiveNode` 真值对象和 `NodeRegistrationView` 统一读模型，负责把附身、装配、worker、onboarding、extension 和 catalog 收束到一致的节点对象体系。

## 📁 路由表

- 真值对象：`nucleus/interfaces/hive_node.py`
- 节点注册视图：`nucleus/interfaces/node_registration_view.py`
- 装配接口：`nucleus/interfaces/node_assembly.py`
- worker/onboarding 投影：`nucleus/interfaces/worker_context.py`、`nucleus/interfaces/external_onboarding.py`

## 1. 目的

`HiveNode Contract` 用于为 SharedBrain 当前兼容轨定义统一的蜂巢节点真值对象。

它不是终局实现的全部治理/联邦/演化细节，而是当前阶段的最小权威 schema，使现有：

- `NodeAssemblySpec`
- `WorkerContext`
- `ExternalAgentOnboarding`
- `ExtensionManifest`
- 后续的 `PossessionSession v2`

都可以向同一个对象投影。

并且当前兼容轨同时引入统一读模型：

- `NodeRegistrationView`

用于收束：

- `WorkerContext.to_node_registration_view()`
- `ExternalAgentOnboarding.to_node_registration_view()`
- `ExtensionManifest.to_node_registration_view()`
- `PossessionSession.to_node_registration_view()`
- `DomainCapabilityCatalog.ExtensionRecord.node_registration_metadata`

## 2. 最小对象

当前统一对象为：

- `HiveNode`

至少包含：

- `node_id`
- `role_id`
- `owner_id`
- `parent_node_id`
- `hive_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `sovereignty_level`
- `identity_profile`
- `persona_profile`
- `skill_bundle`
- `tool_bundle`
- `memory_mounts`
- `governance`
- `lineage`
- `runtime_state`

## 3. 当前约束

- 不推翻现有 `NodeIdentity`、`WorkerContext`、`PossessionSession`
- 当前阶段允许多个 runtime carrier 向 `HiveNode` 做兼容投影
- 不要求所有字段在所有 carrier 中一次性满配，但禁止新增孤立元数据绕开该对象

## 4. 一阶段实现策略

- 在 `nucleus/interfaces/` 提供正式 `HiveNode` interface
- `NodeAssemblySpec` 必须能投影为 `HiveNode`
- `WorkerContext` 必须能投影为 `HiveNode`
- `ExternalAgentOnboarding` 必须能投影为 `HiveNode`
- `ExtensionManifest` / catalog metadata 至少补齐与 `HiveNode` 对齐的治理字段
- 新增 `NodeRegistrationView` 作为 catalog / cockpit / audit / radar 的统一节点注册读模型

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. 系统已有运行态对象能被统一映射到 `HiveNode`
2. 新增治理/主权字段不再散落在多个对象中各自演化
3. `worker / onboarding / extension / possession / catalog` 均能投影到统一节点注册视图
4. 上层文档和实现都把 `HiveNode` 视为蜂巢节点真值对象

## ✍️ 操作规范

- 新增节点相关元数据时，先判断它属于 `HiveNode` 还是 `NodeRegistrationView`
- `HiveNode` 是真值对象，`NodeRegistrationView` 是兼容读模型；不要把两者混用

## 🔗 依赖关系

- 依赖于：`nucleus/interfaces/hive_node.py`、`nucleus/interfaces/node_registration_view.py`
- 被依赖于：`nucleus/interfaces/node_assembly.py`、`nucleus/interfaces/worker_context.py`、`nucleus/interfaces/external_onboarding.py`、`nucleus/interfaces/possession.py`

## ✅ 验证与测试

- `python3 -m pytest tests/unit/nucleus/test_hive_node_contract.py tests/unit/nucleus/test_node_registration_view_contract.py -q --override-ini="addopts="`

## 📚 文档位置

- 同目录相关协议：`docs/20-architecture/protocols/`
- 活跃计划：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## 🔄 如何更新本文件

- 当 `HiveNode` schema 或 `NodeRegistrationView` 字段变化时同步更新
- 修改后运行：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/hive-node-contract.md`
