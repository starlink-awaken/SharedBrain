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
Summary: nucleus/ uses symlinks into organs/D-Execution to grant the kernel visibility of engine and gateway code without duplicating source files.
Tags:
  - symlinks
  - kernel-visibility
  - layer-architecture
  - load-bearing
  - retrospective
---

> **DEPRECATED — Superseded by [ADR-009](./ADR-009-symlink-architecture.md)**
>
> This ADR is a retrospective record of the original Phase 1–5 decision.
> All content has been merged into the canonical ADR-009, which documents the
> full `D_*` / `Z_*` underscore-alias symlink table, Python identifier
> constraint rationale, and governance tool exceptions. Refer to ADR-009 for
> the authoritative specification.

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



# ADR-004: Symlink Architecture for Kernel Visibility (Retrospective Stub)

**Status:** Deprecated — see [ADR-009](./ADR-009-symlink-architecture.md)
**Original Date:** 2024-01-01 (retrospective)
**Superseded by:** ADR-009 (2026-01-15)

This record is preserved for historical traceability only. No implementation
decisions should be based on this document.
