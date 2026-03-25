# Collective Orchestration Contract

## 1. 目的

`Collective Orchestration Contract` 用于把群体运行的“调度意图”收成统一编排载荷。

第一阶段目标不是重写调度器，而是确保外部 worker 至少能拿到一份正式的 orchestration envelope，
明确知道：

- 为什么被调度
- 要执行什么目标
- 由谁控制
- 受什么治理边界约束
- 能动用哪些资源

## 2. 最小对象

当前兼容轨统一对象为：

- `CollectiveOrchestrationEnvelope`

至少包含：

- `orchestration_id`
- `worker_id`
- `role_id`
- `task_id`
- `goal`
- `target`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `governance`
- `resources`
- `input_payload`

## 3. 当前约束

- orchestration envelope 是编排载荷，不直接替代现有 dispatcher / swarm manager
- `WorkerContext` 必须能持久化 orchestration 信息
- `agent_cli` 场景必须把 orchestration payload 写进 context 文件

## 4. 一阶段实现策略

- `orchestration_from_worker_context()` 作为统一投影入口
- `WorkerContext` 增加 `orchestration_id / orchestration_target / orchestration_payload`
- `Hatcher._hatch_agent_cli()` 自动写入 orchestration payload
- `WorkerDispatcher.dispatch_to_swarm()` 在显式提供 `soul_context` 时必须把治理上下文透传到 `SwarmLifecycleManager.spawn()`
- `WorkerDispatcher.dispatch_to_swarm()` 应在透传前补齐最小 orchestration hint，至少包含 `goal / target / input_payload`
- `Hatcher._hatch_agent_cli()` 在 `soul_context.orchestration` 存在时优先采用该 hint，而不是退回默认 `spore_config`
- `WorkerDispatcher.get_swarm_results()` 和 `aggregate_results()` 必须保留 orchestration metadata，供审计和结果关联使用
- 聚合后的 report 应能渲染最小 orchestration 审计视图，而不是只保留原始结果文本

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. collective worker 可以从 `WorkerContext` 读取 orchestration envelope
2. envelope 保留 control plane、治理和资源字段
3. 不破坏现有 `Hatcher` 和 `agent_cli` 启动链路
4. 真实 swarm 分发入口可以显式透传 cockpit / sovereignty 上下文
5. 结果聚合层能够按 worker 维度回看 orchestration metadata
