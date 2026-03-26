# Node Assembly Contract

## 1. 目的

`Node Assembly Contract` 用于把“角色模板 / 角色档案 / 记忆挂载 / 治理默认值”收敛成一份可实例化的节点规格。

第一阶段目标不是重做孵化器，而是先统一：

- 节点规格长什么样
- 如何从现有角色模板生成该规格
- 如何把该规格投影到运行时上下文和谱系记录

## 2. 最小对象

当前兼容轨统一对象为：

- `NodeAssemblySpec`

至少包含：

- `role_id`
- `template_id`
- `template_version`
- `created_by`
- `owner_id`
- `parent_node_id`
- `hive_id`
- `identity_profile`
- `persona_profile`
- `skill_bundle`
- `tool_bundle`
- `memory_mounts`
- `governance`

## 3. 当前约束

- 不让 `nucleus` 反向硬依赖 `organs`
- 通过 duck typing 消费现有 `AgentRole` 和 `RoleProfile`
- `NodeAssemblySpec` 必须能投影为：
  - `WorkerContext`
  - `HiveNode`
  - `LineageRecord`

## 4. 一阶段实现策略

- `assemble_node_from_agent_role()`
- `assemble_node_from_profile()`
- `NodeAssemblySpec.to_worker_context()`
- `NodeAssemblySpec.to_hive_node()`
- `NodeAssemblySpec.instantiate_lineage()`

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. 现有角色模板可生成节点规格
2. 现有角色档案可生成节点规格
3. 节点规格可下发为运行时 `WorkerContext`
4. 节点规格可投影为 `HiveNode`
5. 节点规格可实例化为 `LineageRecord`
