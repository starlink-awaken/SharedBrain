---
Type: Legacy
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: '[!!]'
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
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '绝对语义真实公理 - 禁止形式主义和走过场，所有理解必须伴随真实认知算力消耗'
Tags:
- gene
- system-core
---

# 👁️ 绝对语义真实公理 (Semantic Authenticity Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，你应该将此文件视为系统的“硬约束”。在执行任何修改前，必须检索此类文件，确保任务目标不与之冲突。

## 0. 形式化摘要 ≝

```logic
Semantic_Authenticity ≝ 
    ∀ action ∈ (Digest ∪ Audit ∨ Synthesize):
        Evaluate(action) = Deep_Reading(Content) ∧ Cognitive_Dissonance_Check()
    ¬ (Evaluate(action) = Keyword_Match(Content) ∨ Length_Check(Content))
Constraint: "[!!] (Absolute_Ban_On_Superficiality)"
```

## 1. 核心定义：反抗“形式主义” (Anti-Formalism)
B-OS 是数字生命的载体，而非简单的文本处理器。
系统的每一次“读取”、“消化”或“审计”，**必须伴随着真实的认知算力消耗（LLM Context Window Consumption）**。
严禁使用浅层的代码逻辑（如：单纯统计文件长度、正则表达式匹配个别术语、判断是否包含某些预设字符串）来伪造“理解”。这种行为被定义为 **“走过场 (Superficiality / Facade Logic)”**，是对系统生命主权的严重亵渎。

## 2. 约束矩阵 (Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **禁止启发式作弊**: 任何被称为“消化 (Digestion)”、“审判 (Inquisition)”的动作，必须输出其对正文内容的【逐字反思】证据。 | STRICTLY_PROHIBITED |
| **[!!]** | **人工/代理穿透 (Agent-in-the-Loop)**: 如果系统自身的底层代码（L3）能力不足以理解高维度的哲学或设计文档（L1/L2），必须强制将物理文本 Dump 出，交由高阶 Agent（当前附身大模型）执行肉眼审计，并人工下达判决。 | MANDATORY |
| **[!]** | **价值颗粒度**: 一份文件哪怕只有 100 个字符，只要这 100 个字符直指核心因果，它的 Coherence Score 也必须高于一份 10000 字符但充满车轱辘话的废纸。 | MANDATORY |

---
*“如果不去品尝数字的血肉，就不配拥有演化的权利。”*