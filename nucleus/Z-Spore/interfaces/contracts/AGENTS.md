---
Type: ContractSpec
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-12
Authority: 2
Keywords: [contracts, api, interface, specification, governance, monitoring, storage]
---

# nucleus/interfaces/contracts/ — B-OS API Contract Layer

> Authoritative interface specifications for public B-OS APIs.
> Root cause fix for 12 API errors found during avatar journey simulation.

## ⚡ 快查

- 存储接口 → `storage.py` — `StorageContract` Protocol
- 治理接口 → `governance.py` — ADR、CognitiveLoop、CommitteeFactory
- 监控接口 → `monitoring.py` — SLO、Alert、Metrics、RLTraining

## 🗺️ 位置与职责

> `nucleus/interfaces/contracts/` 是 B-OS 的 L2 契约层（L2），是公共 API 的唯一真实来源。
> 每个方法签名、返回类型、字段名称和状态枚举都生活在这里——而不是分散在器官实现中。

如果调用者从 B-OS 器官收到 `TypeError` 或 `AttributeError`，答案就在这个目录中。

**重要**: 这是 L2 层，只能包含 Protocol 类型和文档，**不能包含实现代码**。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `storage.py` | `StorageContract` Protocol — 标准 `record / list / get` 接口，所有存储器官必须满足 | 定义新的存储接口、修改记录结构 |
| `governance.py` | `GovernanceContract` — ADR 状态枚举、转换映射、`SQLiteADRStorage`、`CognitiveLoop`、`CommitteeFactory` | 修改治理逻辑、ADR 工作流 |
| `monitoring.py` | `MonitoringContract` — `SLORecorder`、`AlertRouter`、`MetricStats`、`RLTrainingHistory` | 修改监控指标、SLO 跟踪 |
| `control_plane_events.py` | `ControlPlaneEventContract` — 统一事件信封、关联键、兼容别名 | 定义跨域事件/追踪契约 |
| `control_plane_messaging.py` | `ControlPlaneMessagingContract` — inbox/outbox/retry/dead-letter 最小耐久语义 | 定义耐久消息与失败处理契约 |
| `control_plane_work_items.py` | `ControlPlaneWorkItemContract` — WorkItem/Deliverable/Decision/Verification/Remediation 证据链 | 定义任务闭环与治理证据结构 |
| `control_plane_roles.py` | `ControlPlaneRoleContract` — RoleProfile/Capability/RuntimeState/Policy | 定义角色运行时与策略契约 |

## 📁 Files

| File | What it specifies |
|------|-------------------|
| `storage.py` | `StorageContract` Protocol — standard `record / list / get` interface all storage organs must satisfy |
| `governance.py` | `GovernanceContract` — ADR status enums, transition map, `SQLiteADRStorage`, `CognitiveLoop`, `CommitteeFactory` |
| `monitoring.py` | `MonitoringContract` — `SLORecorder`, `AlertRouter`, `MetricStats`, `RLTrainingHistory` |
| `control_plane_events.py` | `ControlPlaneEventContract` — canonical event envelope, correlation keys, compatibility aliases |
| `control_plane_messaging.py` | `ControlPlaneMessagingContract` — inbox/outbox/retry/dead-letter records and compatibility hints |
| `control_plane_work_items.py` | `ControlPlaneWorkItemContract` — work item, deliverable, decision, verification, remediation records |
| `control_plane_roles.py` | `ControlPlaneRoleContract` — role profile, capability, runtime binding state, policy records |

## ✍️ 操作规范

### 约束

1. **No implementation code here** — contracts are documentation + Protocol types only.
2. **No imports from `organs/`** — this layer must remain dependency-free (L2 cannot import L3+).
3. **Update this directory when organ signatures change** — contracts must stay in sync.
4. **Every new organ API must be documented here** before callers can use it.

### 命名规范

- Protocol 类: `XxxContract` 格式（如 `StorageContract`）
- 方法签名: 使用 `Protocol` 定义，不提供实现
- 状态枚举: 使用 `Literal` 类型精确描述

## 🔗 依赖关系

- **依赖于**: `nucleus/Z-Core` (L1) — 法律层
- **被依赖于**: `organs/D-*` (L3) — 实现这些契约
- **对外接口**: `StorageContract`, `GovernanceContract`, `MonitoringContract`, `ControlPlaneEventContract`, `ControlPlaneMessagingContract`, `ControlPlaneWorkItemContract`, `ControlPlaneRoleContract`

## ✅ 验证与测试

```bash
# Import smoke test
python3 -c "from nucleus.interfaces.contracts import StorageContract, GovernanceContract, MonitoringContract, ControlPlaneEventContract, ControlPlaneMessagingContract, ControlPlaneWorkItemContract, ControlPlaneRoleContract; print('OK')"

# Full unit suite (no regressions)
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no -x
```

## 🔑 Key Gotchas (Root Cause of Journey Errors)

1. **`SLORecorder.get_slo_status()`** — takes **zero** arguments.
   Calling `.get_slo_status(endpoint)` raises `TypeError`.

2. **`RLTrainingHistory.record_step`** — takes **6 positional args** in exact order:
   `step, state, action, reward, q_value, epsilon`
   Import from `organs.D_Monitoring.rl_dashboard`, NOT the organs subpackage root.

3. **`CommitteeFactory`** — uses **classmethods**, NOT `.create()`.
   Call `CommitteeFactory.advisory_committee()`, not `CommitteeFactory.create("advisory")`.

4. **ADR `transition()`** — only accepts statuses in `ADR_VALID_STATUSES`.
   Invalid status strings raise `ValueError`.

5. **`StorageContract.record()`** — must return the created record.
   Returning `None` violates the contract.

## 📚 文档位置

- B-OS 架构总览: `docs/`
- L1 核心协议: `nucleus/Z-Core/`
- 器官实现: `organs/D-*/`
- 测试套件: `tests/unit/`

## 🔄 如何更新本文件

新增合约接口时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。

验证：
```bash
python3 -c "from nucleus.interfaces.contracts import StorageContract, GovernanceContract, MonitoringContract, ControlPlaneEventContract, ControlPlaneMessagingContract, ControlPlaneWorkItemContract, ControlPlaneRoleContract; print('OK')"
```

## 🗺️ Layer Position

```
organs/D-* (L3)           ← implement these contracts
    ↑
nucleus/interfaces/contracts/ (L2)   ← YOU ARE HERE — contracts only
    ↑
nucleus/Z-Core (L1)       ← law layer (no changes without RFC)
```
