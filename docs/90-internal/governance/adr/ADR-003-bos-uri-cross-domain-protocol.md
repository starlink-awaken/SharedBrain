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

> **DEPRECATED**: Superseded by ADR-006. See [ADR-006](./ADR-006-bos-uri-protocol.md) for the canonical decision including the full `BosURIRouter` implementation, `CrossNodeURIRouter` federation extension, and comprehensive URI table.

# ADR-003: BOS-URI Cross-Domain Protocol

**Status:** Accepted
**Date:** 2024-01-01 (retrospective)
**Deciders:** @Prime, Architecture Committee

---

## Context

As B-OS expanded beyond a single domain, organs in one domain needed to invoke
capabilities in another (e.g., `D-Execution` charging energy from `D-Economy`,
`D-Memory` querying facts for `D-Immunity`).  The first instinct was a direct
Python import:

```python
# FORBIDDEN pattern
from organs.D_Economy.organs.ledger import Ledger
balance = await Ledger().balance(agent_id)
```

This couples the calling organ to the concrete implementation of the callee,
prevents independent deployment, and creates the very layer back-edges ADR-001
prohibits.

---

## Decision

All **cross-domain communication** must use the **BOS-URI protocol**:

```python
result = await self.call_uri("bos://domain/resource/action", payload)
```

Canonical form:

```
bos://{domain}/{resource}/{action}
```

Rules:

1. Direct Python imports across domain boundaries (`organs.D_X` → `organs.D_Y`)
   are **forbidden**.
2. The only permitted cross-domain mechanism is `await self.call_uri(...)` (or
   the CLI wrapper `bos_call()` for out-of-process callers).
3. URI strings must be hard-coded constants or assembled from typed enums — no
   dynamic string concatenation that obscures the call graph.
4. Every organ exposes its public surface through a URI handler registered at
   startup; undocumented URIs must not be called.

This ADR is the *early* declaration of intent; ADR-006 documents the full
expanded protocol including `CrossNodeURIRouter` and federation.

---

## Consequences

### Positive
- Call graph is auditable: grep for `bos://` to find every cross-domain
  dependency.
- Domains can be replaced, mocked, or moved to separate processes without
  changing callers.
- Paves the way for async dispatch, rate limiting, and cross-node federation
  without touching organ code.
- Enables a single observability hook (the router) to capture all inter-domain
  traffic.

### Negative / Trade-offs
- Slightly more boilerplate than a direct import; junior contributors sometimes
  reach for imports first.
- URI typos produce runtime errors rather than import-time errors; must be
  mitigated with a URI registry and static analysis.
- Performance overhead of routing layer is measurable but acceptable given
  the architectural benefits.

---

## Compliance

Evidence of compliance: ADR-006 documents the expanded BOS-URI router.
`make lint-layers` (ADR-008) includes a cross-domain import check.  The
`BosURIRouter` in `organs/D-Execution/organs/uri_router.py` is the canonical
runtime enforcer.
