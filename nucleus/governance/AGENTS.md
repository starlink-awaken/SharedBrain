---
Type: ModuleNavigator
Layer: L2
Domain: nucleus
Module: governance
Status: ACTIVE
Updated: 2026-03-08
Authority: 4
Keywords: [governance, committee, strategy, thinking-paths, collaboration-protocol, meta-orchestration]
---

# 🏛️ nucleus/governance — 元治理层

## ⚡ 快查

- 修改委员会体系 → `committee.py`
- 修改执行策略 → `execution_strategy.py`
- 修改思考路径 → `thinking_paths.py`
- 修改协作协议 → `collab_protocol.py`

## 🗺️ 位置与职责

> `nucleus/governance/` 是 B-OS 的**元治理层**，定义委员会、执行策略、思考路径和协作协议的 Python 实现。
> 这是 conductor/ 中所有治理概念的**唯一真实来源（SSOT）**。
> `conductor/*.py` 文件是向后兼容的薄 re-export 外观层。

## 🔗 依赖关系

- **依赖于**: nucleus.interfaces（角色注册表）
- **被依赖于**: conductor/（re-export 外观），bin/bos_cli/（CLI 命令），conductor/cycle_runner.py

## 📐 层级位置

```
Z-Core (Authority=1) → Z-Spore (Authority=2) → Z-Microkernel (Authority=3)
→ governance (Authority=4) ← 当前模块
→ workflow (Authority=4)
→ organs/ (L3, Authority=5+)
```

## 📁 模块清单

| 文件 | 职责 | 关键导出 |
|------|------|----------|
| `committee.py` | 委员会体系，角色生成，决策权威 | `Committee`, `CommitteeRole`, `CommitteeFactory`, `DecisionAuthority` |
| `execution_strategy.py` | 执行策略（双模型统一） | `StrategyMode`, `StrategyType`, `OrgForm`, `ExecutionPlan`, `ExecutionStrategy` (ABC), `StrategySelector`, `ExecutionStrategyLibrary` |
| `thinking_paths.py` | 思考路径库（双模型统一） | `ThinkingMode`, `ReasoningMode`, `ThinkingStep`, `ThinkingPath`, `ThinkingPathLibrary` |
| `collab_protocol.py` | 协作协议（双模型统一） | `PhaseGateReview`, `PhaseRetrospective`, `GateReviewProtocol`, `RetrospectiveProtocol`, `ADRRecord`, `CollabProtocolRegistry` |

## 🔀 conductor/ 映射关系

| conductor/ 文件 | 映射到 nucleus/governance/ |
|----------------|--------------------------|
| `conductor/execution_strategy.py` | `nucleus/governance/execution_strategy.py` |
| `conductor/thinking_paths.py` | `nucleus/governance/thinking_paths.py` |
| `conductor/collaboration_protocol.py` | `nucleus/governance/collab_protocol.py` (with aliases) |

### 重要别名说明

conductor/collaboration_protocol.py 中的以下名称是 facade 别名：
- `GateReviewProtocol` → `PhaseGateReview`（checklist-based，conductor 风格）
- `RetrospectiveProtocol` → `PhaseRetrospective`（went_well/went_poorly/principles，conductor 风格）

nucleus/governance/collab_protocol.py 中同名类是不同实现：
- `GateReviewProtocol`（dict-based，nucleus 风格）
- `RetrospectiveProtocol`（phase_name + format_markdown，nucleus 风格）

## 🧪 测试覆盖

| 测试文件 | 覆盖模块 |
|----------|----------|
| `tests/unit/test_p7_strategies.py` | execution_strategy.py + thinking_paths.py（nucleus 风格） |
| `tests/unit/test_p7_collab.py` | collab_protocol.py（nucleus 风格） |
| `tests/unit/test_conductor_thinking.py` | thinking_paths.py + collab_protocol.py（conductor 风格） |
| `tests/unit/test_conductor_strategy.py` | execution_strategy.py（conductor 风格） |
