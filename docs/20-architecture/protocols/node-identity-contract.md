# Node Identity Contract

## 1. 目的

`Node Identity Contract` 定义 SharedBrain 中不同运行载体之间共享的最小身份面。

它的目标不是一次性引入完整 `HiveNode` 终局模型，而是在当前实现阶段，为以下对象提供统一投影：

- `WorkerContext`
- `WorkerIdentity`
- `PossessionSession`
- 后续的 `HiveNode` / `CockpitSession` / `CollectiveWorker`

## 2. 背景

当前系统里已经存在多种运行时身份对象：

- role
- possession session
- worker context
- extension record

这些对象都包含身份信息，但表达方式并不统一。  
`Node Identity Contract` 作为兼容轨的第一步，只要求它们先暴露同一块最小 surface。

## 3. 最小身份面

以下字段构成最小共享身份面：

- `node_id`
- `role_id`
- `owner_id`
- `parent_node_id`
- `session_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `source_type`

## 4. 字段语义

### 4.1 node_id

节点唯一标识。

- 对 `WorkerContext` / `WorkerIdentity`，默认取 `worker_id`
- 对 `PossessionSession`，默认取 `soul_data.identity.node_id`，缺失时退回 `role_id`

### 4.2 role_id

当前角色或模板标识。

### 4.3 owner_id

节点最终归属人或主权持有者。

兼容轨中允许：

- `owner_id`
- 或旧字段 `owner`

### 4.4 parent_node_id

节点直接父节点，用于构建主权树、审计责任链和回收路径。

### 4.5 session_id

当前会话标识。

- 对 possession session 必填
- 对 worker context 可为空

### 4.6 run_mode

节点当前运行模式：

- `possession`
- `native`
- `collective`

### 4.7 risk_tier

风险等级，默认 `standard`。

建议值：

- `low`
- `medium`
- `high`
- `critical`
- `standard`

### 4.8 governance_scope

治理归属范围，例如：

- `work-hive`
- `family-hive`
- `cockpit`

### 4.9 source_type

该 identity surface 的来源对象类型，例如：

- `worker_context`
- `worker_identity`
- `possession_session`

## 5. 当前适配规则

### WorkerContext

- 追加兼容字段：
  - `owner_id`
  - `parent_node_id`
  - `run_mode`
  - `risk_tier`
  - `governance_scope`
- 提供 `to_node_identity()`

### WorkerIdentity

- 从环境变量读取扩展字段：
  - `BOS_OWNER_ID`
  - `BOS_PARENT_NODE_ID`
  - `BOS_RUN_MODE`
  - `BOS_RISK_TIER`
  - `BOS_GOVERNANCE_SCOPE`
- 提供 `to_node_identity()`

### PossessionSession

- 从 `soul_data.identity` 中读取：
  - `node_id`
  - `owner_id` 或 `owner`
  - `parent_node_id`
  - `risk_tier`
  - `governance_scope`
- 默认 `run_mode = "possession"`
- 提供 `to_node_identity()`

## 6. 非目标

本 Contract 当前不承担：

- 完整 `HiveNode` 模型定义
- 主权授权矩阵定义
- 全量挂载协议定义
- 群体 runtime 治理 envelope 定义

这些将在后续 Contract 中补齐。

## 7. 成功标准

满足以下条件即可认为第一阶段完成：

1. `WorkerContext`、`WorkerIdentity`、`PossessionSession` 都能投影成同一种 identity surface
2. 新增字段不破坏现有序列化/反序列化与 env-based 流程
3. 测试能证明兼容旧行为，同时支持新的治理字段

