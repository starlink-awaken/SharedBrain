---
Type: Portal
Status: ACTIVE
Layer: L3
Class: Organ
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Upstream: nucleus/Z-Core/L2-Law/
Membrane:
  Protocol: Domain_Contract_v1
  Interfaces:
  - name: eu_ledger
    desc: EU (能量单位) 账本管理接口
  - name: nectar_reward
    desc: Nectar 奖励机制接口
  - name: resource_allocation
    desc: 资源配额分配接口
  Constraints:
  - trigger: EU_TRANSACTION
    action: validate_balance
    desc: 验证 EU 余额充足性
  - trigger: NECTAR_AWARD
    action: calculate_utility_score
    desc: 根据 Utility 计算 Nectar 奖励
Summary: '能量代谢域 - 管理 EU 账本、Nectar 奖励机制和资源配额控制'
Tags:
- domain
- economy
- metabolism
- eu
- nectar
---

# 🏢 D-Economy Domain

## 0. 形式化摘要 ≝

```logic
D_Economy ≝ { EU_Ledger, Nectar_Reward, Resource_Allocation }
EU_Balance(Agent) ≝ Σ(Intake) - Σ(Expenditure)
Nectar(Task) ≝ Utility × Complexity × Novelty
Constraint: "[!]" (Energy_Conservation_Law)
```

## 职责

- **EU 账本管理**: 追踪所有 Agent 的能量单位余额
- **Nectar 奖励**: 根据任务质量计算和分配 Nectar 积分
- **资源配额**: 控制系统资源的分配和消耗
- **代谢监控**: 监控系统整体能量流动和健康度

## 结构
- `rules/`: 域内法则与约束。
- `organs/`: 物理执行器官（代码）。
- `data/`: 域内持久化数据。
- `tests/`: 域内单元与集成测试。
