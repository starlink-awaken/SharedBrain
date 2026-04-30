---
Type: ModuleNavigator
Layer: L0
Domain: nucleus
Module: Z-Genesis
Status: ACTIVE
Updated: 2026-04-30
Authority: 2
Compiled-From: []
Keywords: [genesis, evolution, self-improvement, fitness, mutation, evolution-engine, l0-interfaces]
---

# 🌱 Z-Genesis — 自我演化层 (L0)

## ⚡ 快查

- 演化引擎接口 → `interfaces/evolution_engine.py`
- 演化引擎实现 → `engine/evolution_engine_impl.py`
- 适应度评估 → `engine/fitness_evaluator.py`
- 变异注册表 → `engine/mutation_registry.py`

## 🗺️ 位置与职责

> `nucleus/Z-Genesis/` 是 SharedBrain B-OS 的 **L0 自我演化 / Genesis 层**——负责自主自我改进、演化学习与新能力的孕育。包含演化引擎契约（`interfaces/`）与基础引擎实现（`engine/`）：fitness evaluation、mutation registry、evolution loop driver。
>
> 与 `organs/D-Genesis/` 边界：**Z-Genesis** 是 L0 引擎机制；**D-Genesis** 是 L2 业务编排（包装机制为可被 organ 调用的能力）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/evolution_engine.py` | 演化引擎契约 | 改 API 协议 |
| `engine/evolution_engine_impl.py` | 演化引擎实现 | 改主循环 |
| `engine/fitness_evaluator.py` | 适应度评估 | 改评分逻辑 |
| `engine/mutation_registry.py` | 变异注册表 | 注册新变异类型 |

## ✍️ 操作规范

- L0 纪律：`engine/` 内只允许依赖标准库 + Z-Spore + 本层 `interfaces/`；不可 reverse import organ
- 接口签名变更 = 公开 API 变更 → 向后兼容或 RFC
- 新增 mutation 类型 → 在 `mutation_registry.py` 注册，实现遵循 `evolution_engine.py` 契约
- 与 `organs/D-Genesis/` 协调：本层只暴露能力，业务编排在 organ 完成

## 🔗 依赖关系

- **依赖于**：标准库；Z-Spore 抽象
- **被依赖于**：`organs/D-Genesis/`（如 `evolution_loop.py`）
- **对外接口**：`from nucleus.Z_Genesis.interfaces import EvolutionEngine` 与 `engine.*` 具体实现

## ✅ 验证与测试

```bash
# 层隔离校验
python3 bin/validate_layer_isolation.py

# 完整套
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

## 📚 文档位置

- L0 上层导航：`nucleus/AGENTS.md`
- 实现层：`organs/D_Genesis/AGENTS.md`

## 🔄 如何更新本文件

- 新增 engine 子模块或 interface → 路由表追加
- 修改后跑：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Genesis/AGENTS.md`
