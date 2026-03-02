---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# D-Economy - 能量域组件详解

## 组件概述

D-Economy 是 SharedBrain 的能量账本系统，负责 EU（能量单位）余额管理和 Nectar（奖励）分配。

## 核心职责

### EU 洦本管理

追踪所有 Agent 的能量单位余额。

### Nectar 激励机制

```logic
EU_Balance(Agent) ≝ Σ(Intake) - Σ(Expenditure)

Nectar(Task) ≝ Utility × Complexity × Novelty
```

**奖励计算因素：**
- **Utility**: 实用价值（任务对系统的重要性）
- **Complexity**: 复杂性（任务难度）
- **Novelty**: 新颖性（创新程度）

### 能量守恒法则

`[!]` - 系统资源配额内执行

### 代谢监控

监控系统整体能量流动和健康度。

### 资源配额

控制系统资源的分配和消耗。

## 与其他组件的关系

- **到 Z-Core**: 遵守能量相关的法律协议
- **到 D-Execution**: 根据执行结果分配能量
- **对上层**: 提供系统运行所需的能量支持

## 总结

D-Economy 实现了完整的能量经济系统：
1. EU 洛本管理：追踪所有 Agent 的能量余额
2. Nectar 激励：根据任务质量计算和分配奖励
3. 能量守恒：Rule-R 确保系统在配额内运行
4. 代谢监控：监控系统能量流动和健康度
