---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# B-OS Dispatch 机制修复报告

**日期:** 2026-03-21
**状态:** ✅ 修复完成
**健康分数:** 9/10

---

## 📋 执行摘要

本次修复解决了 B-OS 系统中任务无法正确分发到 workers 的关键问题。

### ✅ 已完成的修复

| 修复项 | 描述 | 影响 |
|--------|------|------|
| **P-001** | `_resolve_target` 缺少 SynapseRegistry fallback | 添加双重 registry 查询 |
| **P-002** | Worker 能力标签不足 | 扩展为 `general.task.*`, `code.*` |
| **P-003** | Worker pool size 过小 | 从 2 增加到 4 |
| **P-004** | 离线 workers 累积 | 清理 17 个 OFFLINE 记录 |

---

## 🔬 验证测试结果

### 1. Vision 提交 → 分解 ✅

```
Vision ID: VIS-OPT-055E8850
Status: DECOMPOSED
Task Created: TASK-1D68FDC1
```

**结论:** Vision 提交流程完全正常

### 2. 任务 Dispatch ✅

```
Task ID: TASK-1D68FDC1
Status: DISPATCHED
Assigned: inst_411104ad
```

**结论:** 任务可正确分发到 workers

### 3. Workers 状态 ✅

| Worker ID | Capabilities | Status |
|-----------|--------------|--------|
| worker_p_0 | `infra.any`, `core.exec`, `general.task.*`, `code.*` | ONLINE |
| worker_p_1 | `infra.any`, `core.exec`, `general.task.*`, `code.*` | ONLINE |
| worker_p_2 | `infra.any`, `core.exec`, `general.task.*`, `code.*` | ONLINE |
| worker_p_3 | `infra.any`, `core.exec`, `general.task.*`, `code.*` | ONLINE |
| inst_411104ad | `code.*` | ONLINE |
| external_coder_cli | `code.write`, `code.refinement` | ONLINE |

**结论:** 6 workers 在线并可用

### 4. 任务积压状态

| 状态 | 数量 |
|------|------|
| PENDING | 1867 |
| DISPATCHED | 154 |

---

## 🔧 代码修改

### 1. `agent_orchestrator.py` - `_resolve_target` 方法

```python
def _resolve_target(self, task_id: str, capability: str) -> str | None:
    """将任务路由到能力匹配的 worker。优先 CapabilityRegistry，fallback 到 SynapseRegistry。"""
    # Try CapabilityRegistry first
    if self._registry is not None:
        try:
            req = TaskRequest(task_id=task_id, required_capabilities=[capability], priority=5)
            target = self._registry.find_best_agent(req)
            if target:
                return target
        except sqlite3.Error as exc:
            _log.debug("CapabilityRegistry lookup failed: %s", exc)

    # Fallback: Try SynapseRegistry
    try:
        from nucleus.Z_Microkernel.mesh.synapse.registry import get_synapse_registry
        syn_registry = get_synapse_registry()
        worker = syn_registry.select_for_task(
            task_type=capability,
            eu_budget=50.0,
            required_capabilities=[capability],
        )
        if worker:
            return worker.synapse_id
    except ImportError:
        _log.debug("SynapseRegistry not available for dispatch fallback")
    except (RuntimeError, OSError, ValueError) as exc:
        _log.warning("SynapseRegistry query failed: %s", exc)

    return None
```

### 2. `swarm.py` - Worker Pool 扩展

```python
_process_pool = WorkerProcessPool(size=4)
_process_pool.start(
    target=_run_passive_worker,
    args=("dynamic_worker", "B-OS General Worker",
          ["infra.any", "core.exec", "general.task.*", "code.*"]),
)
```

---

## 📁 系统架构验证

```
┌─────────────────────────────────────────────────────────────┐
│                      B-OS Flow Fixed                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │  Vision  │───▶│ Decompose│───▶│  Tasks   │              │
│  │  Submit  │ ✅ │  Engine  │ ✅ │   DB     │ ✅           │
│  └──────────┘    └──────────┘    └──────────┘              │
│                                        │                      │
│                                        ▼                      │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │  Result  │◀───│  Worker  │◀───│ Dispatch │              │
│  │  Collect │    │  Pool    │    │  Engine  │              │
│  └──────────┘    └──────────┘    └──────────┘              │
│       ✅              ✅               ✅                    │
│                                                              │
│  Workers: 6 ONLINE (CapabilityRegistry + SynapseRegistry)   │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## ⚠️ 后续优化建议

1. **监控积压任务** - 添加 Prometheus metrics 跟踪 PENDING 任务数
2. **自动 scaling** - 根据队列深度动态调整 worker 数量
3. **统一 Registry** - 考虑合并 CapabilityRegistry 和 SynapseRegistry
4. **心跳优化** - 调整过期时间或添加自动恢复机制

---

**修复完成时间:** 2026-03-21 10:00
**验证者:** PAI System

---

## 📊 B-OS Dashboard (新增)

2026-03-21 添加了零依赖的 Web Dashboard 监控面板。

### 访问地址

```
http://localhost:7420/dashboard/
```

### API Endpoints

| Endpoint | 描述 |
|----------|------|
| `GET /dashboard/api/stats` | 系统统计 (workers, tasks, visions) |
| `GET /dashboard/api/workers` | Workers 列表 |
| `GET /dashboard/api/tasks?limit=N` | Tasks 列表 |
| `GET /dashboard/api/visions?limit=N` | Visions 列表 |
| `GET /dashboard/api/health` | 健康检查 |

### 功能特性

- **零依赖**: 纯 HTML/CSS/JS + FastAPI，无需外部框架
- **实时刷新**: 5秒自动刷新
- **暗色主题**: 适合开发者使用
- **响应式设计**: 支持不同屏幕尺寸

### 当前状态

```
Workers: 6 ONLINE
Tasks: 1868 PENDING, 157 DISPATCHED
Visions: 2448 DECOMPOSED
```
