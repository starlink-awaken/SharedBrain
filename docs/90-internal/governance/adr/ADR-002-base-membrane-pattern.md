---
Type: ADR
Status: Deprecated
Layer: L1
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: All organs must subclass BaseMembrane to gain uniform lifecycle, domain metadata, and health-reporting; direct instantiation of BaseMembrane is forbidden.
Tags:
  - base-membrane
  - lifecycle
  - health
  - organ-contract
  - retrospective
---

> **DEPRECATED**: Superseded by ADR-007. See [ADR-007](./ADR-007-base-membrane-organ-pattern.md) for the canonical decision including metabolic tax, sandbox validation, audit logging, and the full Phase 6 `BaseMembrane` contract.

# ADR-002: BaseMembrane Pattern

**Status:** Accepted
**Date:** 2024-01-01 (retrospective)
**Deciders:** @Prime, Architecture Committee

---

## Context

B-OS organs started as standalone classes with ad-hoc `start()` / `stop()`
methods, inconsistent logging, and no standard way to report health or expose
domain metadata.  As the count of organs grew, the conductor shell had no
reliable way to:

- Start / stop every organ through a single interface.
- Query the health of each organ during watchdog sweeps.
- Discover an organ's `domain`, `layer`, and `version` at runtime without
  inspecting source code.

A shared base class was already sketched in `nucleus/Z-Core`; this ADR
formalises the contract and makes inheritance mandatory.

---

## Decision

Every organ **must** subclass `BaseMembrane` (located in
`nucleus/Z-Core/base_membrane.py`):

```python
from nucleus.Z_Core.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    domain = "D-Execution"
    layer  = "L2"
    version = "1.0.0"

    async def _start(self) -> None:  ...
    async def _stop(self)  -> None:  ...
    async def health(self) -> dict:  ...
```

Additional rules:

1. `BaseMembrane` is an **abstract base** — it must never be instantiated
   directly.
2. Concrete organs must implement `_start`, `_stop`, and `health`.
3. The conductor calls `await organ.start()` (not `_start`) so that the base
   class can apply pre/post hooks uniformly.
4. `health()` must return a dict with at least `{"status": "ok" | "degraded" |
   "down", "organ": self.__class__.__name__}`.

---

## Consequences

### Positive
- Single interface lets the conductor iterate `[organ.start() for organ in
  organs]` without type-switching.
- Health dashboard can poll every organ generically.
- Lifecycle hooks in `BaseMembrane` centralise retry logic, structured logging,
  and metric emission.
- New organs automatically inherit future base improvements (e.g., circuit
  breaker integration).

### Negative / Trade-offs
- All existing organs required a one-time refactor to inherit `BaseMembrane`.
- Adds a coupling point at `nucleus/Z-Core`; changes to `BaseMembrane` can
  ripple to every organ.
- Organs written by external contributors must be educated on the pattern.

---

## Compliance

Evidence of compliance: `ADR-007-base-membrane-pattern.md` (phase-6
re-ratification) documents the expanded contract and the CI check that verifies
every `organs/D-*/organs/**/*.py` class annotated with `# organ` inherits
`BaseMembrane`.
