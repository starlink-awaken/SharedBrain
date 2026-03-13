---
Authority: docs/AGENTS.md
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
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Index
Status: ACTIVE
Layer: L4
Summary: Governance directory — ADRs, technical debt register, and governance implementation reports.
Authority: docs/AGENTS.md
---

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



# Governance

Internal governance documentation for the SharedBrain project. This directory is the authoritative location for architecture decisions, debt tracking, and compliance records.

## Contents

| Path | Description |
|------|-------------|
| [`adr/`](adr/README.md) | Architecture Decision Records |
| [`debt/`](debt/README.md) | Technical debt register |
| [`FILE_ORGANIZATION_REPORT.md`](FILE_ORGANIZATION_REPORT.md) | File system organization analysis |
| [`GOVERNANCE_IMPLEMENTATION_COMPLETE.md`](GOVERNANCE_IMPLEMENTATION_COMPLETE.md) | Governance implementation completion record |
| [`GOVERNANCE_IMPLEMENTATION_PROGRESS.md`](GOVERNANCE_IMPLEMENTATION_PROGRESS.md) | Governance implementation progress log |
| [`PHASE4_REMEDIATION_COMPLETE.md`](PHASE4_REMEDIATION_COMPLETE.md) | Phase 4 remediation completion report |
| [`test_fixes_needed.md`](test_fixes_needed.md) | Outstanding test fixes tracker |

## Tooling

Governance tools reference this directory at `docs/90-internal/governance/`. Do not rename or move without updating governance tooling configuration.
