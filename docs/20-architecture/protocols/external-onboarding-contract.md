# External Onboarding Contract

## 1. 目的

`External Onboarding Contract` 用于把外部执行体接入 SharedBrain 的启动载荷统一起来。

第一阶段目标不是重做 transport，而是统一以下外部载体的 bootstrap 语义：

- `AgentCLI`
- `MCP`
- `A2A`

## 2. 最小对象

当前兼容轨统一对象为：

- `ExternalAgentOnboarding`

至少包含：

- `channel`
- `target`
- `worker_id`
- `role_id`
- `task_id`
- `mcp_endpoint`
- `soul_md_path`
- `owner_id`
- `parent_node_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `bootstrap_payload`

## 3. 当前约束

- onboarding 只是统一 bootstrap 载荷，不直接接管 transport
- `WorkerContext` 必须能持久化 onboarding 信息
- `agent_cli` 场景必须把 onboarding 载荷写进 context 文件

## 4. 一阶段实现策略

- `onboarding_from_worker_context()` 作为统一投影入口
- `WorkerContext` 增加 `onboarding_channel / onboarding_target / onboarding_payload`
- `Hatcher._hatch_agent_cli()` 自动写入 onboarding payload

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. `WorkerContext` 能稳定持久化 onboarding 载荷
2. `agent_cli` 启动后能从 context 文件读到 onboarding 信息
3. onboarding 载荷保留治理字段与驾驶舱字段
