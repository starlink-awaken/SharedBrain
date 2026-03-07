---
Type: Index
Status: ACTIVE
Layer: L4
Summary: Technical debt register — tracked items of known technical debt with priority and resolution path.
Authority: docs/AGENTS.md
---

# Technical Debt Register

Tracks known technical debt in SharedBrain. Each entry describes the debt, its impact, and the planned resolution.

## Schema

| Field | Description |
|-------|-------------|
| ID | `DEBT-NNNN` |
| Area | Component or subsystem affected |
| Description | What the debt is and why it exists |
| Impact | LOW / MEDIUM / HIGH / CRITICAL |
| Resolution | Planned approach to resolve |
| Owner | Agent or team responsible |
| Due | Target sprint or milestone |

## Active Debt

*(No items yet — add entries here as debt is identified.)*

## Resolved Debt

*(Move resolved items here with resolution date and PR/commit reference.)*
