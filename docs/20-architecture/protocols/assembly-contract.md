# Role / Skill / Tool Assembly Contract

## 1. 目的

`Assembly Contract` 用于把 SharedBrain 中“角色定义”“数字分身模板”“运行态角色档案”统一到一套装配语义下。

第一阶段的目标不是重做所有角色系统，而是让：

- `RoleRegistry`
- `AgentRole`
- `RoleProfile`

都能表达同一种最小装配视图。

## 2. 兼容目标

当前必须同时兼容两种来源：

1. 扁平 frontmatter markdown 角色
2. 嵌套 YAML 数字分身模板

## 3. 最小装配视图

统一装配视图至少包含：

- `identity_profile`
- `persona_profile`
- `skill_bundle`
- `tool_bundle`
- `memory_mounts`
- `governance`

## 4. 字段语义

### identity_profile

描述节点“是谁”，至少包括：

- `role_id`
- `name`
- `type` 或 `avatar_type`
- `owner_id`

### persona_profile

描述沟通风格、人格特征、决策倾向。

### skill_bundle

描述节点会做什么。当前兼容轨中主要映射自：

- `capabilities`

### tool_bundle

描述节点可以调用什么操作面。当前兼容轨中主要映射自：

- `permissions.allowed_operations`

### memory_mounts

描述默认挂载的记忆视图。当前兼容轨允许来自：

- `RoleProfile.mounts["memory"]`

### governance

描述约束、访问级别、风险等级和治理元数据。

## 5. 当前兼容实现

### RoleRegistry / AgentRole

要求：

- 能同时解析扁平角色和嵌套数字分身 YAML
- 为每个 `AgentRole` 暴露 `assembly_contract`
- 对扁平角色自动生成 normalized assembly view

### RoleProfile

要求：

- 支持 `capabilities`
- 支持 `mounts`
- 支持 `governance`
- 提供 `to_assembly_contract()`

## 6. 非目标

第一阶段不直接承诺：

- 完整模板继承系统
- 动态 skill learning 注入
- tool approval workflow
- 自动 assembly versioning

## 7. 成功标准

以下条件满足即可认为第一阶段完成：

1. `RoleRegistry` 能读取数字分身 YAML
2. 扁平角色与嵌套角色都能输出 normalized assembly view
3. `RoleProfile` 能导出统一装配视图
4. 现有旧角色和旧测试不被破坏

