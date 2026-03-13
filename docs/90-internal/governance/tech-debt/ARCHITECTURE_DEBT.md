# 架构债务追踪

**创建日期**: 2025-03-13
**版本**: 2.4.0-beta

---

## 摘要

本文档追踪 SharedBrain B-OS 项目中发现的所有架构债务，包括优先级、状态和修复计划。

---

## 债务列表

### DEBT-001: Z-Microkernel 反向导入 organs 模块

| 属性 | 值 |
|------|-----|
| **严重程度** | ~~严重~~ 已接受 |
| **状态** | ✅ 已解决 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py:42-52` |
| **描述** | `_load_coordinator_class()` 直接导入 `organs.D_Execution.organs.execution_coordinator` |

**结论**: 根据 ADR-008，这是 ARCH-02 compliant 的边界穿越模式，已被项目团队接受。

---

### DEBT-003: sys.path 污染

| 属性 | 值 |
|------|-----|
| **严重程度** | 高 |
| **状态** | 🔴 待修复 |
| **位置** | 多处（见下表） |
| **描述** | 核心模块中修改 `sys.path`，导致不可预测的导入行为 |

**影响文件**:

| 文件 | 行数 | 说明 |
|------|------|------|
| `nucleus/Z-Spore/init/base_membrane.py` | 56-61 | 模块级 sys.path 修改 |
| `nucleus/Z-Spore/init/genesis.py` | 32-52 | 多次 sys.path.append |
| `nucleus/Z-Spore/init/bootloader.py` | 62 | sys.path.append |
| `organs/D-Excretion/organs/distiller_daemon.py` | 63 | sys.path.append |
| `organs/D-Execution/organs/engine/life_compiler.py` | 43-46, 136 | sys.path.append |

**修复方案**:
1. 使用 `pyproject.toml` 配置可编辑安装：`pip install -e .`
2. 移除所有模块级的 `sys.path` 修改
3. 为脚本和演示创建统一的启动引导

---

### DEBT-006: 重复的 SQLite 连接模式

| 属性 | 值 |
|------|-----|
| **严重程度** | 中 |
| **状态** | 🟡 部分完成 |
| **位置** | 12+ 个文件 |
| **描述** | 每个模块都实现了相似的 SQLite 连接逻辑 |

**已有解决方案**: `nucleus/Z-Microkernel/utilities/sqlite_utils.py` 提供了：
- `create_connection()` - 创建连接
- `managed_connection()` - 包装连接
- `ConnectionContext` - 上下文管理器

**需要迁移的文件**:
- `organs/D_Governance/organs/evolution_metrics.py`
- `organs/D_Governance/organs/harvest_scheduler.py`
- `organs/D_Governance/organs/audit_query.py`
- `organs/D_Governance/organs/cognitive_loop.py`
- `organs/D_Governance/organs/retrospective.py`
- `organs/D_Governance/organs/adr_storage.py`
- `organs/D-Excretion/organs/archive_manager.py`
- `organs/D-Excretion/organs/knowledge_distiller.py`
- `organs/D-Memory/organs/role_runtime_state_sqlite.py`
- `organs/D-Genesis/organs/memrl/memrl_engine.py`
- `organs/D-Monitoring/rl_dashboard.py`
- `nucleus/Z-Microkernel/organs/event_store.py`

**修复方案**:
1. 将所有 `_connect()` 方法改为使用 `create_connection()`
2. 使用 `managed_connection()` 包装返回值

---

### DEBT-008: BaseMembrane 职责过多

| 属性 | 值 |
|------|-----|
| **严重程度** | 高 |
| **状态** | 🔴 待规划 |
| **位置** | `nucleus/Z-Spore/init/base_membrane.py` |
| **描述** | `BaseMembrane` 类承担过多职责（800+ 行） |

**职责列表**:
1. 生命周期管理
2. 元数据加载
3. 注册客户端
4. 膜验证
5. 代谢计费
6. 安全沙盒
7. 审计日志

**修复方案**:
- 将 `BaseMembrane` 作为接口
- 各职责通过组合而非继承实现

---

### DEBT-011: 异常静默处理

| 属性 | 值 |
|------|-----|
| **严重程度** | 高 |
| **状态** | 🔴 待修复 |
| **位置** | 多处 |
| **描述** | 安全相关错误被静默处理 |

**问题示例**:
```python
# base_membrane.py:216
except Exception:  # noqa: BLE001 — fail-open security reporter
    if os.environ.get("BOS_DEBUG"):
        _log.info("⚠️ [BaseMembrane] Failed to report threat: {e}")
```

**修复方案**:
- 至少记录异常详情
- 使用特定的异常类型

---

## 修复优先级

| 优先级 | 债务ID | 预计工作量 | 影响 |
|--------|--------|------------|------|
| P0 | DEBT-003 | 2 周 | 导入系统稳定性 |
| P1 | DEBT-011 | 1 周 | 安全性 |
| P2 | DEBT-006 | 2 周 | 代码重复 |
| P3 | DEBT-008 | 4 周 | 可维护性 |

---

## 修复进度

- [x] DEBT-001: 已确认为 ARCH-02 compliant
- [ ] DEBT-003: sys.path 污染
- [ ] DEBT-006: SQLite 连接模式
- [ ] DEBT-008: BaseMembrane 职责
- [ ] DEBT-011: 异常处理

---

**下次更新**: 修复任一债务后
