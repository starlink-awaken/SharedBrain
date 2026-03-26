---
Type: Protocol
Layer: L1
Domain: docs
Status: ACTIVE
Updated: '2026-03-26'
Authority: docs/AGENTS.md
Summary: Compatibility-track contract for external agent onboarding payloads.
Tags:
- onboarding
- external-agent
- worker
- node-registration
---

# External Onboarding Contract

## 🗺️ 位置与职责

本文件定义外部执行体接入 SharedBrain 时的统一 onboarding 载荷协议，保证 `WorkerContext`、`ExternalAgentOnboarding` 和外部 agent bootstrap 能共享相同的治理与控制面字段。

## 📁 路由表

- 接口定义：`nucleus/interfaces/external_onboarding.py`
- worker 载体：`nucleus/interfaces/worker_context.py`
- 执行接入：`organs/D-Execution/organs/engine/hatcher.py`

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
- `hive_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `sovereignty_level`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `template_id`
- `template_version`
- `bootstrap_payload`

## 3. 当前约束

- onboarding 只是统一 bootstrap 载荷，不直接接管 transport
- `WorkerContext` 必须能持久化 onboarding 信息
- `agent_cli` 场景必须把 onboarding 载荷写进 context 文件
- `ExternalAgentOnboarding` 必须能投影到统一 `NodeRegistrationView`

## 4. 一阶段实现策略

- `onboarding_from_worker_context()` 作为统一投影入口
- `WorkerContext` 增加 `onboarding_channel / onboarding_target / onboarding_payload`
- `Hatcher._hatch_agent_cli()` 自动写入 onboarding payload
- `ExternalAgentOnboarding.to_node_registration_view()` 作为统一节点注册读模型入口

## 5. 成功标准

满足以下条件即可视为第一阶段完成：

1. `WorkerContext` 能稳定持久化 onboarding 载荷
2. `agent_cli` 启动后能从 context 文件读到 onboarding 信息
3. onboarding 载荷保留治理字段与驾驶舱字段
4. onboarding / worker / extension 三类载体都能映射到一致的节点注册视图

## ✍️ 操作规范

- onboarding 变更优先通过 `ExternalAgentOnboarding` 和 `onboarding_from_worker_context()` 收束
- 不允许 transport 层私自引入一套新的治理字段命名

## 🔗 依赖关系

- 依赖于：`nucleus/interfaces/external_onboarding.py`、`nucleus/interfaces/worker_context.py`
- 被依赖于：`organs/D-Execution/organs/engine/hatcher.py`

## ✅ 验证与测试

- `python3 -m pytest tests/unit/nucleus/test_node_registration_view_contract.py tests/unit/organs/D-Execution/test_hatcher_agent_cli.py -q --override-ini="addopts="`

## 📚 文档位置

- 同目录相关协议：`docs/20-architecture/protocols/`
- 活跃计划：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## 🔄 如何更新本文件

- 当 onboarding payload 字段变化时同步更新
- 修改后运行：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/external-onboarding-contract.md`
