---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Architecture Decision Records — log of significant architectural choices
  and their rationale.
Date: YYYY-MM-DD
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



# Architecture Decision Records (ADR)

This directory stores Architecture Decision Records for SharedBrain. Each ADR documents a significant architectural decision: the context, the options considered, the chosen approach, and the consequences.

## Naming Convention

```
NNNN-kebab-title.md
```

Example: `0001-use-bos-uri-routing.md`

## Template

```markdown# ADR-NNNN: Title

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
| [ADR-001](ADR-001-layer-dependency-arrow.md) | Layer Dependency Arrow (nucleus → organs) | DEPRECATED → ADR-008 | 2024-01-01 (retro) |
| [ADR-002](ADR-002-base-membrane-pattern.md) | BaseMembrane Pattern | DEPRECATED → ADR-007 | 2024-01-01 (retro) |
| [ADR-003](ADR-003-bos-uri-cross-domain-protocol.md) | BOS-URI Cross-Domain Protocol | DEPRECATED → ADR-006 | 2024-01-01 (retro) |
| [ADR-004](ADR-004-symlink-architecture-kernel-visibility.md) | Symlink Architecture for Kernel Visibility | DEPRECATED → ADR-009 | 2024-01-01 (retro) |
| [ADR-005](ADR-005-underscore-alias-import-convention.md) | Underscore-Alias Import Convention | Accepted | 2024-01-01 (retro) |
| [ADR-006](ADR-006-bos-uri-protocol.md) | BOS-URI Cross-Domain Communication Protocol (full) | Accepted · supersedes ADR-003 | 2026-01-15 |
| [ADR-007](ADR-007-base-membrane-organ-pattern.md) | BaseMembrane Pattern (Phase 6 re-ratification) | Accepted · supersedes ADR-002 | 2026-01-15 |
| [ADR-008](ADR-008-layer-arrow-enforcement.md) | Layer-Arrow CI Enforcement | Accepted · supersedes ADR-001 | 2026-01-15 |
| [ADR-009](ADR-009-symlink-architecture.md) | Symlink Architecture (Phase 6 re-ratification) | Accepted · supersedes ADR-004 | 2026-01-15 |
| [ADR-010](ADR-010-zspore-bootstrap-syspath.md) | Z-Spore Bootstrap sys.path | Accepted | 2026-01-15 |
| [ADR-011](ADR-011-cognitive-loop.md) | CognitiveLoop in D-Governance | Decided | 2026-03-08 |
| [ADR-012](ADR-012-structured-errors.md) | BosError + ErrorCatalog Structured Error System | Decided | 2026-03-08 |
| [ADR-013](ADR-013-monitoring-aop.md) | TraceIntegrator AOP in uri_router | Decided | 2026-03-08 |
| [ADR-014](ADR-014-no-new-domains.md) | No New Domains — Sealed at 10 | Decided | 2026-03-08 |
| [ADR-015](ADR-015-z-core-freeze-enforcement.md) | Z-Core Freeze Enforcement | Active | 2026-03-12 |
| [ADR-016](ADR-016-genomic-path-resolution.md) | Genomic Path Resolution | Decided | 2026-03-15 |
| [ADR-017](ADR-017-Genomic-Path-Centralization.md) | Genomic Path Centralization | Approved | 2026-03-16 |
| [ADR-018](ADR-018-a2a-cross-organ-transport.md) | A2A Cross-Organ Transport | Active | 2026-03-12 |
| [ADR-019](ADR-019-llm-rate-limit-retry.md) | LLM Rate-Limit Retry and Backoff Strategy | Active | 2026-03-12 |

### Deprecation Map

The following Phase 1-5 ADRs were retrospective placeholders. Their Phase 6
re-ratifications (higher-numbered) are the canonical references:

| Deprecated | Canonical | Topic |
|------------|-----------|-------|
| ADR-001 | **ADR-008** | Layer dependency arrow + CI enforcement |
| ADR-002 | **ADR-007** | BaseMembrane organ pattern |
| ADR-003 | **ADR-006** | BOS-URI cross-domain protocol |
| ADR-004 | **ADR-009** | Symlink architecture |
