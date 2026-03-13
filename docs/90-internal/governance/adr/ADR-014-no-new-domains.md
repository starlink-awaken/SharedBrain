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
Decision: D-P10-004
Vote: 7/7
Date: 2026-03-08
Authority: Product-Committee
Summary: B-OS domain count sealed at 10. No new D-* domains will be created in Phase 10 or subsequent phases without a constitutional amendment.
Tags:
  - domain-sealing
  - architecture
  - constitutional
  - phase-10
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



# ADR-014: No New Domains — Sealed at 10

**Status**: DECIDED  
**Date**: 2026-03-08  
**Decision**: D-P10-004 (7/7 votes — unanimous)

---

## Context

B-OS has ten L4 business domains:

| # | Domain | Maturity |
|---|--------|---------|
| 1 | D-Execution | 78 |
| 2 | D-Memory | 72 |
| 3 | D-Gateway | 70 |
| 4 | D-Immunity | 68 |
| 5 | D-Economy | 65 |
| 6 | D-Genesis | 60 |
| 7 | D-Logos | 62 |
| 8 | D-Excretion | 40 |
| 9 | D-Governance | 30 |
| 10 | D-Monitoring | 12 |

As Phase 10 planning began, several proposals surfaced for new domains (D-Identity,
D-Cognition, D-Analytics). The committee assessed whether these represented genuinely
new capability spaces or features that belonged within existing domains.

## Decision

**The domain count is sealed at 10.** No new `D-*` domain will be created during
Phase 10. Future phases require a full constitutional amendment (7/7 super-majority)
to unseal.

New capabilities are allocated to existing domains:
- Cognitive orchestration → D-Governance (CognitiveLoop, RetrospectiveEngine)
- Observability analytics → D-Monitoring (MetricsCollector, SLORecorder)
- Identity/role evolution → D-Execution (RoleRuntimeState)

## Rationale

1. **Depth over breadth**: Domains 9 and 10 (D-Governance, D-Monitoring) are at 30%
   and 12% maturity — adding new domains delays deepening existing ones.
2. **Cognitive overhead**: Each new domain adds ~15 integration touchpoints.
3. **10 is symbolic completion**: Maps to the 10 dimensions of the B-OS capability
   model; maintains cognitive tractability for agents navigating the codebase.
4. **Unanimous consensus**: 7/7 vote reflects team-wide alignment.

## Consequences

### Positive
- No new architectural surface area to maintain
- Existing domains receive concentrated investment
- AGENTS.md domain navigation stays stable
- Agents trained on current domain map continue to work correctly

### Negative
- Some features require creative domain assignment (documented in relevant ADRs)
- Potential friction if a genuinely orthogonal capability emerges post-Phase 10

## Amendment Process

To unseal: propose a `D-P{N}-NEW-DOMAIN` vote requiring 7/7 super-majority, with
evidence that the capability does not fit any existing domain.

## Related

- `docs/20-architecture/39-phase10-architecture-spec.md` §演进方向
- `docs/exec-plans/Phase-10-Consolidation.md` §核心成就
- ADR-P10-001 (CognitiveLoop → D-Governance, not a new domain)
