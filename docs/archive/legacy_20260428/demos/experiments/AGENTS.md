---
Type: DomainNavigator
Layer: L2
Domain: docs/archive/legacy_20260428/demos/experiments
Status: ACTIVE
Updated: 2026-05-14
Authority: 3
Keywords: [experiments, tests, validation, attack-tests]
---

# docs/archive/legacy_20260428/demos/experiments/ — Experiments & Tests

## 🗺️ 位置与职责

该目录用于保存 demo 体系中的实验性脚本与压力/安全测试样例。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `attack_recursion_bomb.py` | 递归炸弹防护实验 | 安全边界验证 |
| `spontaneous_refactoring.py` | 自发重构实验 | 演化行为验证 |
| `test_ego_engine.py` | Ego 引擎测试脚本 | 局部能力验证 |
| `tests/` | 批量实验测试集 | 运行回归或专项验证 |

## ✍️ 操作规范

- 实验脚本只用于验证假设，不作为生产入口。
- 高风险脚本应保持显式说明并避免默认自动执行。
- 新增实验需附带可复现实验命令与退出条件。

## 🔗 依赖关系

- 上级 demo 导航：`../AGENTS.md`
- 工具脚本：`../tools/`
- 示例资源：`../examples/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/archive/legacy_20260428/demos/experiments/AGENTS.md
python3 -m pytest docs/archive/legacy_20260428/demos/experiments/tests/ -q --override-ini="addopts="
```

## 📚 文档位置

- Demo 总览：`docs/archive/legacy_20260428/demos/README.md`
- 实验目录：`docs/archive/legacy_20260428/demos/experiments/`

## 🔄 如何更新本文件

- 新增/移除实验脚本时同步更新路由表。
- 高风险实验变更时补充说明并复核验证命令。
