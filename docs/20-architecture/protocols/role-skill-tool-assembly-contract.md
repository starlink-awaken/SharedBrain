---
Type: Protocol
Layer: L1
Domain: docs
Status: ACTIVE
Updated: '2026-03-26'
Authority: docs/AGENTS.md
Summary: Contract for prototype / role / hive template assembly and template-driven node instantiation.
Tags:
- role-template
- hive-template
- assembly
- queen-system
---

# Role / Skill / Tool Assembly Contract

## 🗺️ 位置与职责

本文件定义模板驱动的节点装配协议，负责把基础原型、角色模板和蜂巢模板组合成统一的 `NodeAssemblySpec`。

## 📁 路由表

- 原型 / 角色 / 蜂巢模板：`nucleus/interfaces/template_contracts.py`
- 节点装配规格：`nucleus/interfaces/node_assembly.py`
- 角色与档案兼容面：`nucleus/interfaces/role_registry.py`、`organs/D-Memory/organs/role_profile.py`
- 谱系与治理：`nucleus/interfaces/lineage_governance.py`
- 相关测试：`tests/unit/nucleus/test_role_skill_tool_assembly_contract.py`

## 1. 目的

`Role / Skill / Tool Assembly Contract` 用于把 SharedBrain 的数字生命分化过程收敛成三层稳定模板：

- `PrototypeTemplate`：定义基础原型公理
- `RoleTemplate`：定义可实例化的角色模板
- `HiveTemplate`：定义子蜂巢的默认角色与共享环境

第一阶段目标不是替换 `RoleRegistry` 或 `NodeAssemblySpec`，而是先统一：

- 原型层、角色层、蜂巢层的边界
- 模板之间的组合顺序
- 如何从模板实例化出统一的节点装配规格

## 2. 最小对象

### PrototypeTemplate

必须至少描述：

- `template_id`
- `version`
- `primary_archetype`
- `secondary_archetypes`
- `description`
- `skill_bundle`
- `tool_bundle`
- `memory_mounts`
- `governance`

### RoleTemplate

必须至少描述：

- `template_id`
- `role_id`
- `prototype_id`
- `version`
- `hive_template_id`
- `owner_id`
- `description`
- `primary_archetype`
- `secondary_archetypes`
- `identity_profile`
- `persona_profile`
- `skill_bundle`
- `tool_bundle`
- `memory_mounts`
- `governance`
- `spawn_policy`
- `mutation_policy`

### HiveTemplate

必须至少描述：

- `template_id`
- `version`
- `owner_id`
- `description`
- `default_role_templates`
- `shared_memory_mounts`
- `governance`
- `spawn_policy`
- `mutation_policy`

## 3. Assembly Order

模板装配必须按以下顺序组合：

```text
PrototypeTemplate
→ RoleTemplate
→ HiveTemplate
→ 所有者/父节点/主权覆盖
→ 节点实例（NodeAssemblySpec）
```

装配时必须保持四类对象分离：

- 它是谁 → 身份
- 它知道什么 → 记忆
- 它会什么 → 技能
- 它能做什么 → 工具 + 权限

## 4. 当前约束

- 不重做现有 `RoleRegistry`
- 不让模板直接越过 `NodeAssemblySpec` 进入运行态
- 不把 `HiveTemplate` 和 `HiveNode` 混成同一对象
- 不要求每个模板都立即具备完整生产级验证

第一阶段只要求：

1. 原型模板、角色模板、蜂巢模板可表达
2. 模板可组合出统一的节点装配规格
3. 模板层的默认值能被 lineage / runtime 投影接住
4. `queen_system_v1` 作为首个蜂后相关角色模板可被注册与实例化

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. `TemplateLibrary` 可注册并查询 prototype / role / hive 模板
2. `assemble_node_from_templates()` 可将模板层组合为 `NodeAssemblySpec`
3. 默认模板库包含 `digital_twin_v1`、`digital_steward_v1`、`work_assistant_v1`、`family_health_assistant_v1`、`queen_system_v1`
4. 默认 hive 模板包含 `personal_hive_v1`、`family_hive_v1`、`member_hive_v1`、`work_hive_v1`
5. 模板装配结果可继续投影为 `WorkerContext`、`HiveNode`、`LineageRecord`

## ✍️ 操作规范

- 角色模板与蜂巢模板都应以版本化 template_id 管理
- 模板组合时优先保持原型默认值，再叠加角色值，最后叠加蜂巢与显式覆盖
- `queen_system_v1` 视为蜂后控制面的首个角色模板，不直接替代治理中枢

## 🔗 依赖关系

- 依赖于：`nucleus/interfaces/template_contracts.py`、`nucleus/interfaces/node_assembly.py`
- 被依赖于：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## ✅ 验证与测试

- `python3 -m pytest tests/unit/nucleus/test_role_skill_tool_assembly_contract.py -q --override-ini="addopts="`

## 📚 文档位置

- 同目录相关协议：`docs/20-architecture/protocols/`
- 活跃计划：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## 🔄 如何更新本文件

- 当模板层字段或装配顺序变化时同步更新
- 修改后运行：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/role-skill-tool-assembly-contract.md`
