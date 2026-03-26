---
Type: Protocol
Layer: L1
Domain: docs
Status: ACTIVE
Updated: '2026-03-26'
Authority: docs/AGENTS.md
Summary: Compatibility-track contract for sovereignty and possession runtime projection.
Tags:
- sovereignty
- possession
- cockpit
- runtime-projection
---

# Sovereignty & Possession Contract

## 🗺️ 位置与职责

本文件定义 SharedBrain 在兼容轨上的附身主权协议，约束 `PossessionSession`、`PossessionManager`、`.bos_session` 与驾驶舱控制面如何共享同一份运行态真值。

## 📁 路由表

- 接口定义：`nucleus/interfaces/possession.py`
- 控制面绑定：`nucleus/interfaces/possession_binding.py`
- 管理器实现：`organs/D-Gateway/organs/possession_manager.py`
- CLI 入口：`bin/bos_cli/main.py`
- 驾驶舱消费面：`bin/bos_cli/governance.py`

## 1. 目的

`Sovereignty & Possession Contract` 用于把 SharedBrain 的附身机制，从“角色上下文注入”提升为“受治理的主权会话”。

当前兼容轨目标不是重做 `PossessionManager`，而是为现有附身链路补齐正式 `Possession v2 runtime projection`，使其可以为驾驶舱模式、群体模式治理和未来 `HiveNode` 迁移提供稳定边界。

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
- `hive_id`
- `governance_scope`
- `sovereignty_level`
- `cockpit_mode`
- `run_mode`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `controlled_worker_ids`
- `binding_mode`
- `session_kind`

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

当前兼容轨要求：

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
   - `hive_id`
   - `governance_scope`
   - `sovereignty_level`
   - `control_plane`
   - `controller_session_id`
   - `controller_node_id`
   - `workers`
   - `binding_mode`
   - `session_kind`
   - `source_type`
   - `status`
5. `PossessionManager` 必须暴露当前运行态投影读取口，而不只依赖环境变量：
   - `get_current_runtime_projection()`
6. `.bos_session` 必须只持久化以下控制面真值：
   - `session_id`
   - `role_id`
   - `runtime_projection`
   - `updated_at`
   - `source`

## 6. Possession v2 兼容说明

- 当前仍允许单活 `PossessionManager` 作为默认实现
- `session_kind` 当前只区分：
  - `cockpit`
  - `worker-bound`
- `binding_mode` 当前固定为：
  - `exclusive-single-session`
- `possession_multi_session.py` 是参考实现，不是当前默认主引擎

## 7. 非目标

本阶段不直接承诺：

- 多附身主控并发模型
- 完整的 cockpit permission matrix
- 动态附身授权审批流
- 完整的冻结/回收/降级执行逻辑

## 8. 成功标准

以下条件满足即可视为第一阶段达成：

1. 附身上下文不再只表达 persona/capabilities，而是表达主权和治理语义
2. 不破坏当前 `PossessionManager` 单会话运行机制
3. 现有 swarm / worker 环境仍能兼容消费 `BOS_ROLE_CONTEXT`
4. CLI / cockpit / audit 可统一消费 `runtime_projection`，不再分别解析旧会话文件结构

## ✍️ 操作规范

- 新增附身控制字段时，优先补到 `runtime_projection()` 和 `PossessionBinding`
- `.bos_session` 只能持久化本合同允许的顶层键
- 多会话语义在默认引擎落地前，不得绕过本合同私自扩展本地缓存格式

## 🔗 依赖关系

- 依赖于：`nucleus/interfaces/possession.py`、`nucleus/interfaces/possession_binding.py`
- 被依赖于：`organs/D-Gateway/organs/possession_manager.py`、`bin/bos_cli/main.py`、`bin/bos_cli/governance.py`

## ✅ 验证与测试

- `python3 -m pytest tests/unit/organs/D-Gateway/test_possession_manager.py tests/unit/bin/test_cli_possess.py tests/unit/bin/test_governance_audit_results.py -q --override-ini="addopts="`

## 📚 文档位置

- 同目录相关协议：`docs/20-architecture/protocols/`
- 活跃计划：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## 🔄 如何更新本文件

- 当 `runtime_projection` 字段或 `.bos_session` 结构变化时同步更新
- 修改后运行：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/sovereignty-possession-contract.md`
