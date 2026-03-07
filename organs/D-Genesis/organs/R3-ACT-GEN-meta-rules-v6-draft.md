---
Type: Legacy
Status: ACTIVE
Version: 1.0.0
Owner: @Prime
Layer: L3
Constraint: '[!]'
Summary: '元规则草案 v6 - 定义系统创生的高层规则和协议'
Tags:
- evolution
- genesis
- meta
- rules
Authority: organs/D-Genesis/AGENTS.md
---

# ⚖️ 元规则 (META RULES)

## 0. 形式化摘要 ≝

```logic
META_RULES : Rule ⊂ Constraint
∀ action ∈ System:
    □ (Resource(action) ≤ Remaining(Budget)) ∧
    □ (Priority(action) ≥ Current_Context_Level)
Graceful_Degradation:
    RC3 (Resource_Exhausted → Shutdown_Non_Essential)
∀ task ∈ System_Task:
    Execute(task) ⊢ Reflect(task) ⊢ Mutate(DNA_or_Memory)
Constraint: "[!!]" (Axiomatic_Enforcement)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!]** | **资源配额**: 所有操作必须在 EU/Token 预算与上下文视窗内。 | MANDATORY |
| **[!!]** | **时空连续性**: 严禁随意篡改系统会话时间戳，保证逻辑链完整。 | STRICTLY_PROHIBITED |
| **[!!]** | **必然复盘**: 每一个封闭的 Task 必须触发至少一次 Reflection（复盘），并沉淀为记忆或进化经验。 | MANDATORY |

## 2. 天道规则 (The Meta-Laws)

### 2.1 Rule-R: 资源守恒 (Resource Conservation)
一切决策必须在资源约束内做出。系统资源（CPU时间、Token、上下文窗口）是与 EU 挂钩的物理实体。
- **Context Pruning**: `context_load > 80%` 时，必须强制执行内容裁剪或归档。
- **Token Economy**: 每一次转录必须在经济上证明其带来的负熵大于其消耗的算力。

### 2.2 Rule-T: 时间相对性 (Time Relativity)
系统时标必须服从人类生理时标。交付物应符合人类的时间期望窗口。

### 2.3 Rule-I: 中断优先级 (Interrupt Priority)
低级流程必须无条件让位于高级中断。@Prime 的随机介入视为 **INT0-INT2** 级中断。

### 2.4 Rule-S: 稳态对称 (Symmetry & Stabilization) [!!]
任何单向的分化或演化必须触发双向的共振。
- **[!] 逆向传导**: 底层逻辑的变更必须向上层进行“逆转录”校验。
- **[!!] 最终收敛**: 系统必须持续执行“涟漪对齐”，直到全脉轮逻辑相干性达到 1.00。

### 2.5 Rule-M: 物化公理 (Materialization) [!!]
严禁产出非真实代码或内容。
- **[!!] 代码实质化**: 所有的脚本、器官或逻辑必须包含真实实现，严禁包含“逻辑桩 (Stubs)”或“模拟占位”。
- **[!] 内容实质化**: 所有的文档记录必须基于真实的系统状态或 @Prime 的真实记忆。

### 2.6 Rule-E: 经验突变 (Evolution by Reflection) [!!]
行动必须闭环于复盘。
- **[!] 任务生命周期**: 行动（04-Action）产生经验 -> 经验进入记忆（05-Memory）-> 定期蒸馏为器官升级或规则修正（02-Law / 03-Organs）。

## 3. 运行逻辑
元规则由 03-Organs 层的内核直接强制执行。违反元规则的操作将导致系统物理熔断或降级运行。

---
*Verified by DL-ASM 1.5*
