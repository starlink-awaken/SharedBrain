---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
{}
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: ADR
Status: Deprecated
Layer: L2
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: Cross-domain calls must use the BOS-URI scheme (bos://domain/resource/action); direct cross-domain Python imports are prohibited.
Tags:
  - bos-uri
  - cross-domain
  - routing
  - loose-coupling
  - retrospective
---

> **DEPRECATED — Superseded by [ADR-006](./ADR-006-bos-uri-protocol.md)**
>
> This ADR is a retrospective record of the original Phase 1–5 decision.
> All content has been merged into the canonical ADR-006, which documents the
> full `BosURIRouter` implementation, `CrossNodeURIRouter` federation extension,
> and comprehensive URI table. Refer to ADR-006 for the authoritative
> specification.

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# ADR-003: BOS-URI Cross-Domain Protocol (Retrospective Stub)

**Status:** Deprecated — see [ADR-006](./ADR-006-bos-uri-protocol.md)
**Original Date:** 2024-01-01 (retrospective)
**Superseded by:** ADR-006 (2026-01-15)

This record is preserved for historical traceability only. No implementation
decisions should be based on this document.
