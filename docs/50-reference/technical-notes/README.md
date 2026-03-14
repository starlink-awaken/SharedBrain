---
Type: Index
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Index of technical reference notes for cross-cutting SharedBrain engineering topics.
Tags:
- reference
- index
- technical-notes
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(TechnicalNotesIndex) :
    Define(Goal)    : 为跨切面的技术备忘录提供清晰索引与使用入口
    Define(Scope)   : 治理、闭环、持久化韧性等专题技术说明
□ (Technical_Notes_Discoverable ↔ Engineers_can_find_the_right_note_for_a_specific_concern)
Constraint: "[!!] Index pages must point to active technical notes rather than process artifacts"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要深入一个窄主题但不适合查 API 文档时，先用本页定位对应 technical note。
>
> **使用时机**:
> 1. 需要跨切面技术说明时
> 2. 在治理、韧性、闭环机制间查找专题文档时
>
> **禁止行为**:
> - 不要把 technical notes 当成过程归档或临时讨论纪要

# Technical Notes

Deep-dive technical memos on specific system concerns. These are reference documents — not design proposals, not process artifacts — intended for engineers who need authoritative guidance on a narrow topic.

## Index

| # | Title | Summary |
|---|-------|---------|
| [40](40-ssot-governance-strategy.md) | SSOT Governance Strategy | Single-source-of-truth governance framework and ownership model |
| [41](41-symphony-loop-closure.md) | Symphony Loop Closure | Structural merge loop and `@Devil` integration patterns |
| [42](42-resilience-governance-expansion.md) | Resilience & Governance Expansion | WAL persistence, dynamic RBAC, and fault-tolerant governance |

---

**Maintainer**: Architecture Team
