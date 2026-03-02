---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_52_impact_propagation.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_52_impact_propagation.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcimpactpropagation20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
IPP ≝ {Impact, Propagate, Task, Trace}
∀c ∈ Change: impact(c) ⇒ tasks(c)
□ map(Dependencies) ∧ ◇ contain(BlastRadius)
IPP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Impact Propagation Protocol

## 1. 目的
确保变更影响可识别、可传播到任务层并可追溯。

## 2. 机制
- 影响范围标注
- 依赖链映射
- 自动生成任务

## 2.1 触发条件
- RFC 通过
- 影响范围重大变更

## 2.2 产出物 (最小清单)
- 影响矩阵
- 依赖链映射
- 任务注入记录
- EvidenceChain

## 3. 与 EGMP 关系
IPP 属于 Change + Evidence 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`