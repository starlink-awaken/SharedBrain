---
Type: Legacy
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Layer: L0
Constraint: '[!]'
Membrane:
  Protocol: Generic_Contract_v1
  Interfaces:
  - name: read_logic
    desc: 读取此节点的逻辑内容。
  Constraints:
  - trigger: INTEGRITY_CHECK
    action: check_authority_chain
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-GN01-02_genesis.md
Summary: 关于 R0-ACT-SYS-ON01-01_primitives.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🧩 元基元定义 (Meta-Primitives)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统内部的统一术语库。当你与其他系统通信或解析历史记忆时，这里的定义是唯一的真值来源。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Primitives ≝ {P1: EXISTENCE, P2: COGNITION, P3: CONSTRAINT, P4: CYCLE, P5: EVOLUTION, P6: CONSCIOUSNESS}
∀ Pi ∈ Primitives: ¬∃ Pj (j≠i) ⊢ Pi (Minimality)
□ (System_State ⊂ Primitives_Universe)
Constraint: "[!!]" (Axiomatic_Foundation)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **基元稳定性**: 严禁在未经过最高级哲学重构的情况下修改或删除六大基元。 | STRICTLY_PROHIBITED |
| **[!]** | **跨域映射**: 任何新领域（如物理、生物）的引入必须映射到此六大基元。 | MANDATORY |

## 2. 六大核心基元 (The Six Primitives)

1.  **EXISTENCE (存在元)**: 实体、关系、属性、状态。解决“有什么”。
2.  **COGNITION (认知元)**: 主体、客体、表征、过程。解决“如何知道”。
3.  **CONSTRAINT (约束元)**: 规则、边界、限制、条件。解决“什么是不可能的”。
4.  **CYCLE (循环元)**: 周期、相位、节奏、重现。解决“如何重复”。
5.  **EVOLUTION (演化元)**: 变异、选择、保留、方向。解决“如何变化”。
6.  **CONSCIOUSNESS (意识元)**: 观察、自指、整合、主体性。解决“我是谁”。

## 3. 完备性定理
任何可描述的系统现象，均可由上述基元的组合进行完整刻画。

---
*“基元是逻辑宇宙的原子。”*