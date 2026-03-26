# Sovereignty & Possession Contract

## 1. 目的

`Sovereignty & Possession Contract` 用于把 SharedBrain 的附身机制，从“角色上下文注入”提升为“受治理的主权会话”。

第一阶段目标不是重做 `PossessionManager`，而是为现有附身链路补齐最小主权元数据，使其可以为驾驶舱模式、群体模式治理和未来 `HiveNode` 迁移提供稳定边界。

## 2. 作用范围

当前 Contract 适用于：

- `PossessionSession`
- `PossessionManager`
- `BOS_ROLE_CONTEXT`
- 依赖附身上下文的 swarm / worker / orchestration 流程

## 3. 契约要求

附身会话必须至少暴露以下治理字段：

- `owner_id`
- `parent_node_id`
- `governance_scope`
- `sovereignty_level`
- `cockpit_mode`
- `run_mode`

## 4. 字段语义

### owner_id

最终主权归属人。  
兼容轨允许从以下字段读取：

- `owner_id`
- `owner`

### parent_node_id

附身节点所在主权树中的直接父节点。

### governance_scope

当前治理范围。示例：

- `cockpit`
- `work-hive`
- `family-hive`

### sovereignty_level

会话当前主权层级。示例：

- `root`
- `root-delegated`
- `domain`
- `specialist`

### cockpit_mode

布尔值。  
为 `True` 时，表示该附身会话具备驾驶舱语义，即：

- 可以作为群体模式主控视角
- 可以承载更高优先级的治理判断
- 后续应具备更严格的审计与人工确认要求

### run_mode

附身会话固定为：

- `possession`

## 5. 当前兼容实现

第一阶段要求：

1. `PossessionSession.role_context()` 必须返回上述治理字段
2. `PossessionManager.enter_possession()` 注入的 `BOS_ROLE_CONTEXT` 必须包含这些字段
3. `PossessionSession.to_node_identity()` 至少能映射：
   - `node_id`
   - `role_id`
   - `owner_id`
   - `parent_node_id`
   - `session_id`
   - `run_mode`
   - `risk_tier`
   - `governance_scope`
4. `PossessionSession.runtime_projection()` 必须提供正式运行态投影视图，至少包含：
   - `session_id`
   - `state`
   - `node_identity`
   - `role_context`
5. `PossessionManager` 必须暴露当前运行态投影读取口，而不只依赖环境变量：
   - `get_current_runtime_projection()`

## 6. 非目标

本阶段不直接承诺：

- 多附身主控并发模型
- 完整的 cockpit permission matrix
- 动态附身授权审批流
- 完整的冻结/回收/降级执行逻辑

## 7. 成功标准

以下条件满足即可视为第一阶段达成：

1. 附身上下文不再只表达 persona/capabilities，而是表达主权和治理语义
2. 不破坏当前 `PossessionManager` 单会话运行机制
3. 现有 swarm / worker 环境仍能兼容消费 `BOS_ROLE_CONTEXT`
