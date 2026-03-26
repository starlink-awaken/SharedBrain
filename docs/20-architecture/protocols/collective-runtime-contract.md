---
Type: Protocol
Layer: L1
Domain: docs
Status: ACTIVE
Updated: '2026-03-26'
Authority: docs/AGENTS.md
Summary: Compatibility-track contract for collective runtime governance metadata.
Tags:
- collective-runtime
- worker
- extension
- catalog
---

# Collective Runtime Contract

## 🗺️ 位置与职责

本文件定义群体运行态的最小治理字段和统一读模型边界，确保 worker、extension、catalog 与控制面消费同一套运行元数据。

## 📁 路由表

- worker 接口：`nucleus/interfaces/worker_context.py`
- extension manifest：`organs/D-Execution/organs/extension_interface.py`
- catalog：`nucleus/Z-Microkernel/organs/domain_capability_catalog.py`
- 执行域测试：`tests/unit/organs/D-Execution/test_collective_runtime_contract.py`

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
- `hive_id`
- `run_mode`
- `risk_tier`
- `governance_scope`
- `sovereignty_level`
- `tool_permissions`
- `memory_mounts`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `template_id`
- `template_version`
- `source_type`
- `status`

## 3. 当前约束

### WorkerContext

必须能持久化并回读：

- `tool_permissions`
- `memory_mounts`
- `hive_id`
- `sovereignty_level`
- `control_plane`
- `controller_session_id`
- `controller_node_id`
- `template_id`
- `template_version`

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
另外必须提供统一 `node_registration_metadata` 读模型，供 catalog / audit / cockpit / radar 复用。

## 4. 一阶段实现策略

- 不重做 extension lifecycle
- 不重做 catalog schema
- 复用 `metadata` 承载治理信息
- 复用 `WorkerContext` JSON file 承载治理信息
- 新增 `NodeRegistrationView` 作为统一节点注册视图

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
4. `worker / onboarding / extension / catalog` 至少形成单向可追溯的统一节点注册链
5. 不破坏现有 extension framework 的基础行为

## ✍️ 操作规范

- collective runtime 新增字段必须先落在统一接口，再进入 catalog 和 CLI 消费面
- 禁止 cockpit / audit / radar 为不同载体维护不同字段映射表

## 🔗 依赖关系

- 依赖于：`nucleus/interfaces/worker_context.py`、`nucleus/interfaces/node_registration_view.py`
- 被依赖于：`organs/D-Execution/organs/extension_interface.py`、`nucleus/Z-Microkernel/organs/domain_capability_catalog.py`

## ✅ 验证与测试

- `python3 -m pytest tests/unit/organs/D-Execution/test_collective_runtime_contract.py tests/unit/nucleus/test_node_registration_view_contract.py -q --override-ini="addopts="`

## 📚 文档位置

- 同目录相关协议：`docs/20-architecture/protocols/`
- 活跃计划：`docs/25-implementation/active/20260325-hive-sovereignty-program/tasks.md`

## 🔄 如何更新本文件

- 当 collective runtime 最小字段集变化时同步更新
- 修改后运行：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/protocols/collective-runtime-contract.md`
