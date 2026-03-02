---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_89_value_weighting.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_89_value_weighting.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcvalueweighting20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
VWP ≝ {Value, Weight, Feedback, Sanction}
∀w ∈ Worker: weight(w) ← feedback(w)
□ reward(quality) ∧ ◇ correct(deviation)
VWP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Value & Weighting Protocol

## 1. 目的
建立价值评价体系与 Worker 权重反馈机制。

## 2. 核心指标
- 问题贡献值
- 执行质量值
- 闭环完整度
- 协作影响值

## 2.1 触发条件
- 任务交付完成
- 复盘产出
- 审计结果生成

## 2.2 产出物 (最小清单)
- 权重评分记录
- 激励/惩戒记录
- EvidenceChain

## 3. 与 EGMP 关系
VWP 属于 Value 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`