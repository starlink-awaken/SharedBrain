---
Type: DomainNavigator
Layer: L1
Domain: D-Harness
Status: ACTIVE
Updated: 2026-03-27
Authority: 3
Compiled-From: []
Keywords: [harness, testing, arena, validation, snapshot, benchmark]
---

# 🧪 D-Harness — Testing & Validation Domain

## ⚡ 快查

- 测试控制器 → `core/harness_controller.py`
- Arena 评估 → `arena/arena_harness.py`
- 模型验证 → `validation/model_validator.py`
- 结晶化引擎 → `validation/crystallization_engine.py`
- 快照管理 → `snapshot/snapshot_manager.py`

## 🗺️ 位置与职责

> `D-Harness/` 负责 B-OS 的测试框架、竞技场评估、模型验证和知识结晶化。
> 从 `D-Execution` 拆分而来（Phase 2, 2026-03-27）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 测试核心 | 控制器、配置、日志、指标 |
| `arena/` | 竞技场 | benchmark、self-review、bug replay |
| `validation/` | 验证 | 模型验证、结晶化、输出重塑 |
| `snapshot/` | 快照 | 执行态快照管理 |

## 🔗 依赖关系

- **依赖于**: `nucleus/`, `organs/D-Execution/`, `organs/D-Memory/`
- **被依赖于**: `tests/`, `docs/archive/legacy_20260428/demos/`

## ✅ 验证

```bash
python3 -m pytest tests/unit/organs/D-Harness/ -q
```
