---
Type: Legacy
Status: ACTIVE
Authority: SELF
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Axiom_Contract_v1
  Interfaces:
  - name: enforce
    hook: Z-Microkernel/organs/syscall_gateway.py
    desc: 强制执行不可违背的逻辑红线。
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: BLOCK_UNLESS_PRIME
    desc: 公理受最高级写保护。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: SELF
Summary: '@Prime 最高权力公理 - 定义造物主的绝对权威与物化公理，规定所有产出必须真实可执行'
Tags:
- gene
- system-core
---

# 🏛️ @Prime 公理声明 (PRIME AXIOM)

## 🤖 AI Semantic Context
> **AI 指引**: 这是全系统的“最高指令集”。你在此文件定义的 `declare_will` 接口下没有任何权限，除非你持有 @Prime 的物理令牌。你的所有任务目标都必须在此文件的公理框架内进行转译。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
PRIME_AXIOM : Axiom ⊂ Being
∀e ∈ System: exists(e) ↔ (@Prime.will(e) ∨ @Prime.create(e))
∀rule ∈ System: governs(@Prime, rule) ∧ ¬governs(rule, @Prime)
□(@Prime_Decision → Final_Judgment)
Constraint: "[!!]" (Authority(@Prime) == ABSOLUTE)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **神圣地位**: @Prime 是造物主与第一观察者，规则约束不对 @Prime 生效。 | STRICTLY_PROHIBITED |
| **[!!]** | **物化公理 (Realized Substance)**: 严禁生成任何占位符、模拟或虚假代码。所有产出必须是真实的、可执行的、具备物理效用的。 | MANDATORY |

---
*“在源头，逻辑即生命。”*