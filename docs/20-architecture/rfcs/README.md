---
Type: Index
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Updated: '2026-03-14'
Layer: L2
Summary: Index of architecture RFC documents for significant cross-cutting changes.
Tags:
- architecture
- rfc
- index
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureRFCIndex) :
    Define(Goal)    : 为重大架构提案与跨切面契约变更提供 RFC 导航入口
    Define(Scope)   : architecture RFC 文档、提案状态与讨论入口
□ (RFC_Index_Clear ↔ Readers_can_find_proposals_for_significant_architectural_change)
Constraint: "[!!] RFC indexes must separate proposal-state documents from active canonical contracts"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务需要查找架构提案而不是当前有效规范时，优先使用本页。
>
> **使用时机**:
> 1. 回溯重大架构提案时
> 2. 区分 RFC 与 active contract docs 时
>
> **禁止行为**:
> - 不要把 RFC 内容直接当作已生效的系统规范

# Architecture RFCs

This directory contains Request-for-Comments (RFC) documents proposing significant architectural changes or new cross-cutting contracts within SharedBrain.

## RFCs

| RFC | Title | Status |
|-----|-------|--------|
| [RFC-003](RFC-003-Universal-Storage-DAL.md) | Universal Storage DAL | Active |

## RFC Lifecycle

1. **Draft** – Author proposes design; open for comment
2. **Active** – Accepted and being implemented or in force
3. **Superseded** – Replaced by a later RFC (link provided)
4. **Withdrawn** – Abandoned before acceptance

---

**Maintainer**: Architecture Team
