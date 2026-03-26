# HiveNode Contract

## 1. 目的

`HiveNode Contract` 用于为 SharedBrain 当前兼容轨定义统一的蜂巢节点真值对象。

它不是终局实现的全部治理/联邦/演化细节，而是当前阶段的最小权威 schema，使现有：

- `NodeAssemblySpec`
- `WorkerContext`
- `ExternalAgentOnboarding`
- `ExtensionManifest`
- 后续的 `PossessionSession v2`

都可以向同一个对象投影。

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

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. 系统已有运行态对象能被统一映射到 `HiveNode`
2. 新增治理/主权字段不再散落在多个对象中各自演化
3. 上层文档和实现都把 `HiveNode` 视为蜂巢节点真值对象
