---
Type: ModuleNavigator
Layer: L2
Domain: nucleus
Module: Z-Microkernel
Status: ACTIVE
Updated: 2026-03-14
Authority: 3
Compiled-From: []
Keywords: [microkernel, self-healing, metrics-oracle, routing, dht, crdt]
---

# ⚙️ Z-Microkernel — 微内核运行时引擎

## ⚡ 快查

- 修改指标与自愈触发 → `engine/metrics_oracle.py` 或 `engine/health_trigger.py`
- 修改自愈协调逻辑 → `engine/self_healer.py`
- 修改跨域路由 → `organs/uri_router.py` (注: P9 期间 `gateways/uri_router.py` 已迁至 `organs/uri_router.py`)
- ⚠️ 此层改动影响全系统，需要充分测试

## 🗺️ 位置与职责

> `Z-Microkernel/` 是 SharedBrain B-OS 的**运行时路由、调度与自愈引擎**。负责全息路由分发、基于真实指标的自主健康监控与自愈、Agent 会话生命周期管理、以及 P2P Mesh 拓扑维护。

---

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `engine/metrics_oracle.py` | 系统指标先知：对接 D-Immunity 审计账本提供真实健康分 | 修改指标统计逻辑 |
| `engine/health_trigger.py` | 健康阈值触发器：监控评分并在劣化时发起自愈信号 | 修改报警阈值 (默认 0.8) |
| `engine/self_healer.py` | 自愈协调器：联动 D-Genesis (策略) 与 D-Logos (执行) | 修改自动化修复链路 |
| `organs/uri_router.py` | URI 路由器核心：支持 action 级路由与 P2P 广播 | 添加新路由、修改分发策略 |
| `mesh/` | 分布式 Mesh：含 Kademlia DHT 实现 (`D-Gateway` 同步) | 修改 P2P 发现算法 |

| `mesh/` | 分布式 Mesh：`bus/`, `data/`, `discovery/`, `protocols/`, `routing/`, `synapse/` | 修改 P2P 发现、跨节点路由、Synapse 链路 |
| `orchestrator/` | 任务编排：`agent_daemon_base.py`, `lifecycle/`, `workers/`, `role_execution_engine.py` | 修改 Agent 生命周期、Worker 角色执行、任务调度 |
| `syscall/` | 系统调用接口：`security/`, `security_manager.py`, `sovereign_shield.py`, `role_policy_gate.py`, `durable_message_bridge.py` | 添加新系统调用、修改权限策略、安全管控 |
| `infrastructure/` | 底层基础设施支撑 | 修改底层 I/O、连接池、基础设施组件 |
| `utilities/` | 通用工具函数 | 添加内核级工具函数 |
| `data/` | 运行时内核数据（临时状态、缓冲区）| 调试内核数据状态 |
| `organs/` | Z-Microkernel 内部器官，含 `microkernel/` 子包（存储 ABC `IStorageProvider`、LLM provider ABC，P9 迁入自 `nucleus/interfaces/microkernel/`）| 查看/修改内核级存储或 LLM 抽象接口 |

---

## ✍️ 操作规范

### 命名规范
- Python 模块: `snake_case.py`
- 测试文件: `test_{module_name}.py`
- 网关类: `{Name}Gateway` (继承 `BaseMembrane` 或 `CognitiveGateway`)

### 导入规则（严格）
- ✅ 可 import: `nucleus.Z_Core.*`, `nucleus.Z_Spore.engine.*`, `nucleus.interfaces.*`
- ✅ 可 import: Python 标准库、`requirements/core.txt` 中的第三方包
- ❌ **禁止** import: `organs.D_*` 任何模块（通过 BOS-URI 通信）
- ❌ **禁止** import: `bos_daemon.*`, `conductor.*`（单向依赖）

### BOS-URI 路由格式
```
bos://{domain}/{resource}/{action}
# 示例:
bos://memory/facts/query
bos://execution/task/submit
bos://immunity/audit/log
```

### 约束
- 所有 Gateway 类必须继承 `BaseMembrane`（`gateways/base_membrane.py`）
- `syscall/` 中的权限检查不可绕过；新增系统调用必须在 `permissions/` 中注册
- `engine/session_manager.py` 是会话的唯一权威来源，不得在其他地方持有会话状态
- 异步代码遵循 `nucleus/ASYNC_POLICY.md` 中的规范

---

## 🔗 依赖关系

- **依赖于**: `nucleus.Z_Core` (规则读取), `nucleus.Z_Spore.engine` (动力层), `nucleus.interfaces` (协议定义)
- **被依赖于**: `organs/D-*` (通过 BOS-URI), `bos_daemon/` (启动时注册路由), `conductor/` (编排任务分发)
- **对外接口**:
  - `nucleus.Z_Microkernel.engine.session_manager.SessionManager`
  - `nucleus.Z_Microkernel.gateways.uri_router.URIRouter`
  - `nucleus.Z_Microkernel.syscall.security_manager.SecurityManager`

---

## ✅ 验证与测试

```bash
# 运行 Z-Microkernel 单元测试
python3 -m pytest tests/unit/nucleus/Z-Microkernel/ -q --override-ini="addopts=" --timeout=60

# 运行路由相关测试
python3 -m pytest tests/ -q --override-ini="addopts=" --timeout=60 -k "routing or gateway or session"
```

- **测试位置**: `tests/unit/nucleus/Z-Microkernel/`
- **验收标准**: 全部通过，0 失败

---

## 📚 文档位置

| 类型 | 路径 |
|------|------|
| 架构文档 | `docs/20-architecture/` |
| 异步规范 | `nucleus/ASYNC_POLICY.md` |
| 重组记录 | `nucleus/Z-Microkernel/REORGANIZATION_COMPLETE.md` |
| API 参考 | `docs/60-api/nucleus/` |
| 决策记录 | `docs/90-internal/governance/adr/` |

---

## 🔄 如何更新本文件

新增系统调用/路由能力时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Microkernel/AGENTS.md`
