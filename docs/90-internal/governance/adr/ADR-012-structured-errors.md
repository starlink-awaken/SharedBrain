---
Type: ADR
Status: DECIDED
Layer: L2
Phase: 10
Decision: D-P10-006
Vote: 6/7
Date: 2026-03-08
Authority: Product-Committee
Summary: BosError + ErrorCatalog structured error system replaces unstructured worker error messages (TD-004).
Tags:
  - structured-errors
  - bos-error
  - error-catalog
  - td-004
  - phase-10a
---

# ADR P10-002: BosError + ErrorCatalog Structured Error System

**Status**: DECIDED  
**Date**: 2026-03-08  
**Decision**: D-P10-006 (6/7 votes)

---

## Context

B-OS worker components raised bare Python exceptions with unstructured string messages
(TD-004). Agent-parseable error handling was blocked because exceptions contained no
machine-readable error codes, domain prefix, or severity metadata. AlertRouter could
not route errors without a domain prefix, and RetrospectiveEngine could not classify
lesson categories from raw exception messages.

## Decision

Introduce `BosError` (structured exception) and `ErrorCatalog` (typed error registry)
as contracts in `nucleus/interfaces/`. The error code format is:

```
E{domain_code}{sequence}
```

Domain code table (from spec):
| Domain | Code |
|---|---|
| D-Execution | EX |
| D-Memory | ME |
| D-Monitoring | MO |
| D-Governance | GO |
| D-Immunity | IM |
| D-Gateway | GW |
| Z-Microkernel | ZK |

All new organ code **must** raise `BosError` (or a registered subclass) instead of
bare exceptions. Existing code is migrated progressively (TD-002 type annotation
sweep).

## Consequences

### Positive
- AlertRouter can route by error code prefix without string parsing
- RetrospectiveEngine classifies errors by domain automatically
- Agent parsers receive JSON-serialisable error payloads
- TD-004 fully resolved

### Negative
- All existing `raise ValueError(...)` patterns must be migrated (ongoing)
- Minor import overhead in hot paths (mitigated by lazy catalog loading)

## Implementation

```
nucleus/interfaces/structured_error.py  (BosError, ErrorCatalog)
tests/unit/test_m10_structured_error.py (≥10 tests)
```

## Related

- TD-004: Worker error messages unstructured
- Commit: `1d9b3779b` (feat(interfaces): 结构化错误体系 BosError + ErrorCatalog)
- `docs/20-architecture/39-phase10-architecture-spec.md` §Phase-10A modules
