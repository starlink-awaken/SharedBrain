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
Status: DECIDED
Layer: L2
Phase: 10
Decision: D-P10-005
Vote: 5/7
Date: 2026-03-08
Authority: Product-Committee
Summary: CognitiveLoop (OBSERVE→THINK→ACT→LEARN) placed in D-Governance domain as cognitive orchestration organ.
Tags:
  - cognitive-loop
  - d-governance
  - architecture
  - phase-10b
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



# ADR-011: CognitiveLoop in D-Governance

**Status**: DECIDED  
**Date**: 2026-03-08  
**Decision**: D-P10-005 (5/7 votes)

---

## Context

B-OS lacked a formal cognitive cycle connecting observation to action to learning.
Prior to Phase 10B, the system had rich domain organs (D-Execution, D-Memory, etc.)
but no organ that coordinated the full OBSERVE → THINK → ACT → LEARN sequence across
phases and iterations. CycleRunner existed but tracked phases without providing a
structured cognitive iteration model.

## Decision

Implement CognitiveLoop (OBSERVE → THINK → ACT → LEARN) as a D-Governance organ,
**not** a nucleus-level component. This keeps it domain-specific, testable via unit
tests, and aligned with the B-OS principle that cognitive orchestration belongs to
the governance domain.

The four phases map to concrete system interactions:
- **OBSERVE**: MetricsCollector + EventStore snapshot
- **THINK**: ThinkingPath / Committee deliberation hooks
- **ACT**: CycleRunner.run_iteration() dispatch
- **LEARN**: RetrospectiveEngine.capture_lessons()

## Consequences

### Positive
- D-Governance becomes the canonical cognitive orchestration domain
- CycleRunner optionally delegates to CognitiveLoop for rich iteration tracking
- Each phase can record retrospectives via RetrospectiveEngine
- Unit-testable with no nucleus mocking required

### Negative
- D-Governance now has dual responsibility (governance policy + cognitive loop)
- Cross-domain calls (OBSERVE from D-Monitoring, LEARN into D-Memory) require
  BOS-URI dispatch, adding latency

## Implementation

```
organs/D_Governance/organs/cognitive_loop.py
organs/D_Governance/organs/retrospective.py
tests/unit/test_m10_cognitive_loop.py  (≥12 tests)
```

## Related

- ADR-P10-005 (in phase spec): CognitiveLoop domain placement
- `docs/20-architecture/39-phase10-architecture-spec.md`
- Commit: `56ec7a292` (feat(governance): Phase 10B LOOP)
