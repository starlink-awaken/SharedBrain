---
Type: ADR
Status: DECIDED
Layer: L2
Phase: 10
Decision: D-P10-002
Vote: 5/7
Date: 2026-03-08
Authority: Product-Committee
Summary: TraceIntegrator AOP pattern wired into uri_router.py to close end-to-end trace gaps (TD-015 partial).
Tags:
  - monitoring
  - aop
  - trace-integrator
  - uri-router
  - phase-10a
---

# ADR P10-003: TraceIntegrator AOP in uri_router

**Status**: DECIDED  
**Date**: 2026-03-08  
**Decision**: D-P10-002 (5/7 votes)

---

## Context

The B-OS microkernel `uri_router.py` dispatched every BOS-URI call but emitted no
trace spans. D-Monitoring had `TraceContext` and `MetricsCollector` but they were
never invoked from the routing layer — the observability pipeline was an island.
SLO recording (TD-015) had no call site in the hot path.

The committee evaluated two options:
1. **Manual instrumentation** — add trace calls inline in each organ
2. **AOP decorator** — wrap uri_router dispatch with a cross-cutting trace concern

## Decision

Adopt **AOP decorator** approach: `TraceIntegrator` is applied as a post-dispatch
hook inside `uri_router.py`. Every resolved BOS-URI call automatically:

1. Creates a `TraceContext` span
2. Records latency to `MetricsCollector`
3. Invokes `SLORecorder.record()` (resolves TD-015)
4. Publishes completion event to `CognitiveBus`

This is the only approved location for automatic SLO recording. Organs **must not**
manually duplicate this logic.

## Consequences

### Positive
- Single choke-point instrumentation — no per-organ boilerplate
- TD-015 resolved: every BOS-URI dispatch now feeds SLO pipeline
- Full-stack traces available for retrospective analysis
- AlertRouter receives real latency/error data

### Negative
- uri_router.py becomes a dependency of D-Monitoring (monitoring import in kernel)
- Mitigated by soft import (`try/except ImportError`) to maintain kernel purity

## Implementation

```
organs/D-Monitoring/organs/trace_integrator.py
nucleus/Z-Microkernel/organs/uri_router.py  (AOP hook injection)
tests/unit/test_m10_trace_integrator.py
```

## Related

- TD-015: SLO pipeline no real recording call
- Commit: `b2de755dc` (feat(D-Monitoring): observability base)
- ADR-P10-001 §OBSERVE phase — TraceIntegrator feeds CognitiveLoop OBSERVE
