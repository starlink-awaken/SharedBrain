---
Type: Executive
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L4
Constraint: "[!!] REFLEX_ARC_ORCHESTRATION"
Summary: '任务编排执行官 - 负责任务的计划、验证、代谢、执行和记忆，实现原子反射弧'
---

# 🕴️ 任务编排执行官 (Task Orchestrator)

## 0. 形式化摘要 ≝

```logic
Orchestrate(Intent) : 
    Step 1: Planning(Intent) ⊢ Sequence(Action)
    Step 2: Verification(Action) ⊢ (Immune_Check ∧ Personality_Match)
    Step 3: Metabolism(Action) ⊢ EU_Allocation
    Step 4: Execution(Action) ⊢ Tool_Invocation
    Step 5: Memory(Action) ⊢ Trinity_Sync
Constraint: "[!!]" (Atomic_Reflex_Arc)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **原子反射**: 一个任务只有在所有 5 个步骤都成功后才标记为 DONE。 | MANDATORY |
| **[!]** | **失败回滚**: 如果在步骤 2-4 发生错误，必须触发 `03-Organs` 的回滚保护。 | MANDATORY |

## 2. 任务反射弧 (The Reflex Arc) [!!]

每一个来自 01-Mind 的意图，必须通过以下物理路径：

### A. 意图解析 (Input)
- 读取 `01-Mind/01-mission/vision-seed.md` 确认当前人格。

### B. 安全与性格审计 (Pre-check)
- 调用 `03-Organs/immune/sovereign-shield/access_controller.py`。
- 调用 `02-Law/03-standards/02-personality-metrics-standard.md`。

### C. 能量分配 (Metabolism)
- 调用 `03-Organs/metabolic/energy_ledger.py`。

### D. 记忆固化 (Output)
- 动作结果通过 `03-Organs/metabolic/memory_trinity_syncer.py` 写入 05-Memory。

---
*“意志不只是想，更是做。”*
