---
Type: Architecture
Status: Production
Authority: R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: 20
Constraint: [!!] Domain_Complete
---

# 领域架构文档

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Domain_Architecture(Ω) :
    Define(Domains) : {Memory, Economy, Execution, Immunity, Genesis, Excretion}
    Define(Domain_Coupling) : Low ↔ ∀ d1, d2 ∈ Domains: Interface(d1, d2) ⊂ Public_API
    Validate(Decomposition) : ∀ domain ∈ Domains: HasSingleResponsibility(domain)
    Validate(Independence) : ∀ domain ∈ Domains: CanOperateIndependently(domain)
    Validate(Interfaces) : ∀ domain ∈ Domains: HasWellDefinedInterfaces(domain)
□ (System_Cohesion ↔ ∀ function ∈ Functions: ∃ domain ∈ Domains: BelongsTo(function, domain))
Constraint: "[!!]" (Domain_Complete: All domains documented, boundaries clear)
```

## 1. 约束矩阵

| 约束维度 | 约束条件 | 优先级 | 处理策略 |
|---------|---------|-------|---------|
| 领域划分 | 六大器官域 | P0 | 单一职责 |
| 领域耦合 | 低耦合 | P0 | 公开 API |
| 独立性 | 可独立运行 | P1 | 接口定义 |
| 文档完整 | 每域有文档 | P1 | 持续更新 |

## 文档列表

- [角色-Worker 解耦](21-role-worker-decoupling.md) - 角色与 Worker 解耦架构

## 领域划分

SharedBrain 系统按照生物学隐喻划分为多个领域（器官）：

- **D-Memory**：记忆系统
- **D-Economy**：能量经济系统
- **D-Execution**：执行系统
- **D-Immunity**：免疫系统
- **D-Genesis**：生成系统

每个领域应有独立的架构文档。

---

**维护者**：架构团队
