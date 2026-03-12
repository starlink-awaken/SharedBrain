---
Type: Index
Status: ACTIVE
Layer: L4
Summary: Architecture Decision Records — log of significant architectural choices and their rationale.
Authority: docs/AGENTS.md
---

# Architecture Decision Records (ADR)

This directory stores Architecture Decision Records for SharedBrain. Each ADR documents a significant architectural decision: the context, the options considered, the chosen approach, and the consequences.

## Naming Convention

```
NNNN-kebab-title.md
```

Example: `0001-use-bos-uri-routing.md`

## Template

```markdown
---
Type: ADR
Status: PROPOSED | ACCEPTED | DEPRECATED | SUPERSEDED
Layer: L2
Summary: One-sentence summary of the decision.
Date: YYYY-MM-DD
---

# ADR-NNNN: Title

## Status
ACCEPTED

## Context
What problem or situation prompted this decision?

## Decision
What was decided?

## Consequences
What are the results — positive and negative?
```

## Index

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| [ADR-001](ADR-001-layer-dependency-arrow.md) | Layer Dependency Arrow (nucleus → organs) | Accepted | 2024-01-01 (retro) |
| [ADR-002](ADR-002-base-membrane-pattern.md) | BaseMembrane Pattern | Accepted | 2024-01-01 (retro) |
| [ADR-003](ADR-003-bos-uri-cross-domain-protocol.md) | BOS-URI Cross-Domain Protocol | Accepted | 2024-01-01 (retro) |
| [ADR-004](ADR-004-symlink-architecture-kernel-visibility.md) | Symlink Architecture for Kernel Visibility | Accepted | 2024-01-01 (retro) |
| [ADR-005](ADR-005-underscore-alias-import-convention.md) | Underscore-Alias Import Convention | Accepted | 2024-01-01 (retro) |
| [ADR-006](ADR-006-bos-uri-protocol.md) | BOS-URI Cross-Domain Communication Protocol (full) | Accepted | 2026-01-15 |
| [ADR-007](ADR-007-base-membrane-organ-pattern.md) | BaseMembrane Pattern (Phase 6 re-ratification) | Accepted | 2026-01-15 |
| [ADR-008](ADR-008-layer-arrow-enforcement.md) | Layer-Arrow CI Enforcement | Accepted | 2026-01-15 |
| [ADR-009](ADR-009-symlink-architecture.md) | Symlink Architecture (Phase 6 re-ratification) | Accepted | 2026-01-15 |
| [ADR-010](ADR-010-zspore-bootstrap-syspath.md) | Z-Spore Bootstrap sys.path | Accepted | 2026-01-15 |
| [ADR-011](ADR-011-cognitive-loop.md) | CognitiveLoop in D-Governance | Decided | 2026-03-08 |
| [ADR-012](ADR-012-structured-errors.md) | BosError + ErrorCatalog Structured Error System | Decided | 2026-03-08 |
| [ADR-013](ADR-013-monitoring-aop.md) | TraceIntegrator AOP in uri_router | Decided | 2026-03-08 |
| [ADR-014](ADR-014-no-new-domains.md) | No New Domains — Sealed at 10 | Decided | 2026-03-08 |
