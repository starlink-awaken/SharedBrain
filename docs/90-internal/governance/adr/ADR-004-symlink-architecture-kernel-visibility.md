---
Type: ADR
Status: Deprecated
Layer: L1
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: nucleus/ uses symlinks into organs/D-Execution to grant the kernel visibility of engine and gateway code without duplicating source files.
Tags:
  - symlinks
  - kernel-visibility
  - layer-architecture
  - load-bearing
  - retrospective
---

> **DEPRECATED**: Superseded by ADR-009. See [ADR-009](./ADR-009-symlink-architecture.md) for the canonical decision covering the full `D_*` / `Z_*` underscore-alias symlink table, Python identifier constraint rationale, and governance tool exceptions.

# ADR-004: Symlink Architecture for Kernel Visibility

**Status:** Accepted
**Date:** 2024-01-01 (retrospective)
**Deciders:** @Prime, Architecture Committee

---

## Context

`nucleus/Z-Spore` bootstraps the entire runtime and therefore needs to import
the execution engine (`engine/`) to wire workers at startup.
`nucleus/Z-Microkernel` hosts the gateway layer (`gateways/`) that routes
external requests into the kernel.

Both modules are developed and owned by `D-Execution`.  Copying them into
`nucleus/` would create two sources of truth; importing them directly from
`organs/D-Execution` would violate ADR-001 (organs must not be imported by
nucleus layers that are *lower* in the stack than the organ's layer).

The resolution is **symlinks**: `nucleus/Z-Spore/engine/` and
`nucleus/Z-Microkernel/gateways/` are symlinks that resolve to the organ
source, granting the *appearance* of kernel-resident code without duplication.

---

## Decision

1. `nucleus/Z-Spore/engine/` → symlink → `organs/D-Execution/organs/engine/`
2. `nucleus/Z-Microkernel/gateways/` → symlink → `organs/D-Execution/organs/gateways/`

Rules:

1. These symlinks are **load-bearing** — removing them breaks the bootstrap
   sequence.  They must not be deleted without a migration plan.
2. The layer-enforcement scanner (ADR-008) **must** skip files that resolve
   to a path outside `nucleus/` when traversing symlinks; false-positive
   violations are expected otherwise.
3. New symlinks into `organs/` from `nucleus/` require an ADR amendment or a
   new ADR.
4. Git must be configured to track symlinks (`core.symlinks = true`); CI must
   verify this setting.

---

## Consequences

### Positive
- Single source of truth for engine and gateway code — edits in
  `organs/D-Execution` are immediately visible to the kernel.
- Maintains the conceptual layer illusion: kernel code "has" an engine without
  owning it.
- No extra build step to sync copies.

### Negative / Trade-offs
- Symlinks are invisible to developers unfamiliar with the pattern; mandatory
  documentation (this ADR + inline `README` in each symlink target dir).
- Windows environments may not support symlinks without `Developer Mode` or
  admin privileges — contributors on Windows must be warned.
- Layer scanner requires a carve-out (documented in ADR-008) to avoid false
  violations, adding complexity to the CI check.
- `git clone --no-local` or shallow clones can silently break symlinks;
  CI must validate symlink integrity as part of the build gate.

---

## Compliance

Evidence of compliance: `ADR-009-symlink-architecture.md` is the phase-6+
re-ratification and expansion of this decision.  The CI job `make check-symlinks`
verifies that each declared symlink resolves to the expected target.
