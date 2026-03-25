# Lineage Governance Contract

## 1. 目的

`Lineage Governance Contract` 用于给 SharedBrain 的数字生命节点补上最小治理骨架：

- 节点从哪里来
- 使用了哪个模板
- 由谁创建、谁负责
- 当前处于什么治理状态
- 冻结 / 降级 / 回收这些高风险动作如何留痕

第一阶段目标不是把蜂后体系、审计中心、运维 SOP 一次性做完，而是先统一最小对象：

- `LineageRecord`
- `GovernanceState`
- `GovernanceEvent`

## 2. 最小对象

### LineageRecord

必须至少描述：

- `node_id`
- `role_id`
- `owner_id`
- `parent_node_id`
- `hive_id`
- `template_id`
- `template_version`
- `created_by`
- `created_at`
- `source_type`
- `governance_scope`
- `risk_tier`
- `lineage_path`
- `governance`

### GovernanceState

第一阶段只要求四种稳定状态：

- `ACTIVE`
- `FROZEN`
- `DEGRADED`
- `RECLAIMED`

### GovernanceEvent

每次治理动作都必须记录：

- `action`
- `actor_id`
- `reason`
- `previous_status`
- `current_status`
- `occurred_at`

## 3. 最小动作语义

当前兼容轨支持四种动作：

- `FREEZE`
- `DOWNGRADE`
- `RECLAIM`
- `RESTORE`

允许的第一阶段状态转换：

- `ACTIVE -> FROZEN`
- `ACTIVE -> DEGRADED`
- `ACTIVE -> RECLAIMED`
- `FROZEN -> DEGRADED`
- `FROZEN -> ACTIVE`
- `FROZEN -> RECLAIMED`
- `DEGRADED -> FROZEN`
- `DEGRADED -> ACTIVE`
- `DEGRADED -> RECLAIMED`

`RECLAIMED` 是终态，不允许继续治理动作。

## 4. 当前约束

- 不重做现有 swarm / self-healing / audit 子系统
- 不直接承诺审批引擎
- 不直接承诺自动回收器
- 不要求现有所有 worker 立刻写入 lineage

第一阶段只要求：

1. 任意 `NodeIdentity` 都能投影为 `LineageRecord`
2. 冻结 / 降级 / 回收动作有统一状态机
3. 每次动作都能留下结构化事件历史

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. `LineageRecord.from_node_identity()` 可用
2. `GovernanceState.apply_action()` 能强约束状态流
3. `RECLAIMED` 被视为终态并阻止后续动作
4. 所有治理动作都可序列化输出，用于后续审计与存档
5. 现有 `WorkerContext`、`PossessionSession`、`ExtensionManifest` 至少有一层 compatibility adapter 可投影为 `LineageRecord`
