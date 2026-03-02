---
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Archetype_Source: Z-Spore/archetypes/cells/law_37_deletion_approval.md
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R2-ACT-SYS-CE01-law_37_deletion_approval.md via Shadow Reasoning.'
Tags:
- cell
- differentiated
---

## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Rfcdeletionapproval20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
DAP ≝ {Request, Approve, Trash, Purge}
∀d ∈ Deletion: approved(d) ⇒ permitted(d)
□ gate(Authority) ∧ ◇ recoverable(d)
DAP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Deletion Approval Protocol

## 1. 目的
对高风险删除提供审批流程，避免误删与越权。

## 1.1 EGMP 归属轴
- Authority + Evidence

## 2. 触发条件
- L2 及以上目录删除
- 关键清单文件删除
- 回收站清空或永久删除

## 3. 流程
1. 删除申请
2. 审批与记录
3. 进入回收站
4. 需要时执行永久删除

## 4. 产出物 (最小清单)
- 删除申请记录
- 审批记录
- EvidenceChain

## 4. 与 EGMP 关系
DAP 属于 Authority + Evidence 轴。
## 元机制族引用

- 元机制族引用：`05-Memory/05-knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`