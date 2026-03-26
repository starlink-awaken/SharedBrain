# Memory Mount Contract

## 1. 目的

`Memory Mount Contract` 定义 SharedBrain 在当前兼容轨阶段，如何把记忆访问建模为“挂载视图”，而不是“全量复制”。

第一阶段只要求系统能够描述挂载面，不直接重写现有存储引擎。

## 2. 合同范围

当前 Contract 适用于：

- `MemoryManager`
- `RoleMemoryManager`
- `HarvestContextInjector`
- 后续的 `HiveNode` / `MountSet`

## 3. 核心原则

- 挂载优先于复制
- 视图优先于原始库直给
- 最低必要加载
- 公共优先，私有审慎

## 4. 一阶段挂载类型

兼容轨第一阶段至少支持以下挂载类型描述：

- `root`
- `shared`
- `domain`
- `federated`
- `runtime`

## 5. 最小字段

挂载描述对象至少包含：

- `mount_type`
- `mount_id`
- `source`
- `strategy`
- `writable`
- `role_id`
- `scope`

其中：

- `strategy` 第一阶段默认 `view`
- `writable` 用于区分只读视图和读写挂载
- `owner_id` 用于标记当前视图归属的节点 / 角色
- `governance_scope` 用于标记该视图所在的主权范围

## 6. 当前兼容实现

### MemoryManager

提供：

- `describe_mounts(domain_id, include_root, include_federated)`
- `summarize_mounts(domain_id, include_root, include_federated)`

用于描述当前 manager 暴露的挂载视图。

其 `describe()` 可进一步暴露 `mount_summary`，作为上层 observability / governance 的轻量主权视图摘要。

`bos memory stats` 也可消费该摘要，在不触碰底层 storage/search service 的前提下，对 CLI observability 暴露最小主权视图：

- `owner_id`
- `primary_scope`
- `writable_mount_ids`

当显式指定 role 运行态时，同一 CLI 面可进一步消费 `summarize_role_mounts(role_id)`，暴露 role-scoped sovereign summary，而不必另起第二套 memory 观测命令。

### RoleMemoryManager

提供：

- `describe_role_mounts(role_id)`
- `summarize_role_mounts(role_id)`
- `describe_role_runtime(role_id)`

用于描述角色运行态可见的 role-scoped memory views。

其中 `describe_role_runtime(role_id)` 应在 role-scoped mount summary 之上，再补一层轻量 read model，例如：

- `role_id`
- `mount_summary`
- `memory_counts`

该 read model 可进一步被执行态消费，例如写入 role→worker 映射会话的 `state_snapshot.memory_runtime_summary`，避免这层主权视图只停留在 memory 域内部。

### HarvestContextInjector

Prompt 中显式说明默认 memory mount policy，避免注入过程完全隐式。

### Service-facing Context

当 memory service 需要暴露主权视图，但自身并不天然持有 role/task 运行态时，应优先接收显式上下文对象，而不是自行猜测：

- `MemorySovereigntyContext`

例如：

- `StorageService.get_stats(context=...)`
- `SearchService.search(..., context=...)`

在该模式下：

- 返回值可附带 `sovereignty_context`
- 读模型应优先把该上下文作为授权过滤输入，而不只是回显标签
- 持久化产物不应把 request-scoped context 一起写回底层 `stats.json`

## 7. 非目标

第一阶段不直接承诺：

- 联邦同步协议落地
- 细粒度记忆授权引擎
- 真正的根主权视图裁剪执行器
- 全量 memory lineage 机制

## 8. 成功标准

以下条件满足即可认为第一阶段完成：

1. 系统能以统一对象描述挂载视图
2. `MemoryManager` 覆盖五类 contract-level mounts
3. `RoleMemoryManager` 能暴露 role-scoped mount metadata
4. 注入 prompt 明确说明其 memory mount policy
