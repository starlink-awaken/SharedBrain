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
Layer: L1
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: Unidirectional dependency arrow — organs/D-* → Z-Microkernel → Z-Core → Z-Spore — established as the single permitted import direction across all layers.
Tags:
  - layer-arrow
  - dependency-direction
  - architecture
  - retrospective
---

> **DEPRECATED — Superseded by [ADR-008](./ADR-008-layer-arrow-enforcement.md)**
>
> This ADR is a retrospective record of the original Phase 1–5 decision.
> All content has been merged into the canonical ADR-008, which adds CI
> enforcement rules, lazy-import guards, and the `# noqa: PLC0415` audit
> convention. Refer to ADR-008 for the authoritative specification.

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



# ADR-001: Layer Dependency Arrow (Retrospective Stub)

**Status:** Deprecated — see [ADR-008](./ADR-008-layer-arrow-enforcement.md)
**Original Date:** 2024-01-01 (retrospective)
**Superseded by:** ADR-008 (2026-01-15)

This record is preserved for historical traceability only. No implementation
decisions should be based on this document.
