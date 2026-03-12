---
Type: ADR
Status: Deprecated
Layer: L1
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: Unidirectional dependency arrow — organs/D-* → Z-Microkernel → Z-Core → Z-Spore — established as the single permitted import direction across all layers.
Tags:
  - layer-arrow
  - dependency-direction
  - architecture
  - retrospective
---

> **DEPRECATED**: Superseded by ADR-008. See [ADR-008](./ADR-008-layer-arrow-enforcement.md) for the canonical decision including CI enforcement rules, lazy-import guards, and `# noqa: PLC0415` audit convention.

# ADR-001: Layer Dependency Arrow (nucleus → organs)

**Status:** Accepted
**Date:** 2024-01-01 (retrospective)
**Deciders:** @Prime, Architecture Committee

---

## Context

SharedBrain / B-OS is partitioned into three concentric rings:

- **nucleus/** — kernel layers (`Z-Spore`, `Z-Core`, `Z-Microkernel`) that own
  bootstrapping, capability registration, and cross-domain routing
- **organs/** — domain packages (`D-Execution`, `D-Memory`, `D-Economy`,
  `D-Gateway`, `D-Immunity`, …) that implement biological metaphors
- **conductor/** — the outer shell that composes organs at runtime

Without an explicit rule, any engineer can write `from nucleus.Z_Core import X`
inside `Z-Spore`, or `from organs.D_Execution import Y` inside `Z-Microkernel`.
Such back-edges create circular import graphs, make testing harder, and prevent
independent evolution of layers.

---

## Decision

Adopt a **strict unidirectional dependency arrow**:

```
organs/D-*  →  nucleus/Z-Microkernel  →  nucleus/Z-Core  →  nucleus/Z-Spore
```

Rules derived from this decision:

1. `Z-Spore` may not import from `Z-Core`, `Z-Microkernel`, or any organ.
2. `Z-Core` may import from `Z-Spore` only.
3. `Z-Microkernel` may import from `Z-Core` and `Z-Spore` only.
4. Organs (`D-*`) may import from any nucleus layer but **never** from each
   other via direct Python import (see ADR-003 for cross-organ calls).
5. `conductor/` may import from any layer.

---

## Consequences

### Positive
- Eliminates circular import errors at module load time.
- Each layer can be unit-tested in isolation with minimal mocking.
- Enables independent versioning and future extraction of `Z-Spore` as a
  standalone package.
- Clear mental model: dependency arrows always point inward / downward.

### Negative / Trade-offs
- Organs cannot share utility code via direct import; shared helpers must live
  in `nucleus/Z-Core` or be duplicated.
- Enforcing the rule requires a static analysis step in CI (see ADR-008).
- Symlinks that grant kernel visibility into organ code require a carve-out in
  the layer scanner (see ADR-004 and ADR-008).

---

## Compliance

Evidence of compliance: `ADR-008-layer-arrow-enforcement.md` documents the
automated scanner that fails CI when a back-edge is detected.  The scan is
exercised on every commit via `make lint-layers`.
