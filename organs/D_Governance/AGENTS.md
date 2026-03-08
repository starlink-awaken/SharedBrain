---
Type: ModuleNavigator
Layer: L3
Domain: D-Governance
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [governance, committee, strategy, thinking-paths, collaboration-protocol, workflow, cycle-runner, meta-orchestration]
---

# 🏛️ D-Governance — 元治理能力域

## ⚡ 快查

| 模块 | 路径 |
|------|------|
| 委员会体系 | `organs/committee.py` |
| 执行策略 | `organs/execution_strategy.py` |
| 思考路径 | `organs/thinking_paths.py` |
| 协作协议 | `organs/collab_protocol.py` |
| 工作流引擎 | `organs/workflow_engine.py` |
| 阶段管理器 | `organs/phase_manager.py` |
| 周期运行器 | `organs/cycle_runner.py` |

## 🗺️ 位置与职责

> `D-Governance` 是 B-OS 的**元治理能力域**（唯一真实来源 SSOT）。
> 定义 B-OS 系统如何组织开发周期、决策机制、执行策略和协作协议。

## 📐 层级位置

```
Z-Core (Authority=1) → Z-Microkernel (Authority=3)
→ D-Governance (Authority=5, 元治理域) ← 当前域
→ D-Execution (执行域) → D-Economy (经济域) → ...
```

## 🔗 依赖关系

- **依赖于**: stdlib, dataclasses
- **被依赖于**: bin/bos_cli/, tests/
- **不依赖**: 其他 D-* 域（保持域间解耦）

## ✅ 验证

```bash
python3 -c "from organs.D_Governance.organs.committee import CommitteeFactory; print('OK')"
python3 -m pytest tests/unit/test_p7_committee.py --override-ini="addopts=" -q
```

## 📚 文档

- nucleus/governance/AGENTS.md — 已迁移，原路径废弃
- nucleus/workflow/AGENTS.md — 已迁移，原路径废弃
