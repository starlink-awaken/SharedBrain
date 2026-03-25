# Collective Runtime Contract

## 1. 目的

`Collective Runtime Contract` 用于把 SharedBrain 中的群体执行面，从“能力发现 + worker 调度”推进为“可治理的群体运行面”。

第一阶段目标不是重做 swarm runtime，而是让以下对象都能表达治理元数据：

- `WorkerContext`
- `ExtensionManifest`
- `InstalledExtension`
- `DomainCapabilityCatalog.ExtensionRecord`

## 2. 最小治理字段

当前兼容轨最小治理字段包括：

- `owner_id`
- `parent_node_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `tool_permissions`
- `memory_mounts`

## 3. 当前约束

### WorkerContext

必须能持久化并回读：

- `tool_permissions`
- `memory_mounts`

### ExtensionManifest

必须能描述：

- 运行模式
- 主权归属
- 风险等级
- 工具权限
- 记忆挂载

### InstalledExtension

必须能保留 collective runtime 的治理字段，以便后续 registry / lifecycle / ops 可见。

### DomainCapabilityCatalog

必须能通过 `metadata` 持久化 collective runtime 治理字段。
同时 `ExtensionRecord` 必须暴露显式 `governance_metadata` 视图，
避免调用方重复手写键筛选逻辑。

## 4. 一阶段实现策略

- 不重做 extension lifecycle
- 不重做 catalog schema
- 复用 `metadata` 承载治理信息
- 复用 `WorkerContext` JSON file 承载治理信息

## 5. 非目标

当前阶段不直接承诺：

- 细粒度审批流
- 多节点调度仲裁器
- 真正的 runtime policy enforcement engine
- 全链路 collective runtime telemetry

## 6. 成功标准

以下条件满足即可认为第一阶段完成：

1. `WorkerContext` 能带 collective runtime 治理字段
2. `ExtensionManifest` 和 `InstalledExtension` 能表达这些字段
3. `DomainCapabilityCatalog` 能保留这些字段并支持发现
4. 不破坏现有 extension framework 的基础行为
