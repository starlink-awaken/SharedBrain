---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Supersedes: ADR-002
Layer: L3
Phase: 6-9
Date: 2026-01-15
Summary: All B-OS organs must inherit BaseMembrane; never instantiate BaseMembrane
  directly. The base class enforces metabolic tax, sandbox validation, lifecycle management,
  and audit logging.
Tags:
- base-membrane
- organ-pattern
- architecture
- phase-6-9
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



# ADR-007: BaseMembrane Organ Pattern

**Status:** Accepted
**Date:** 2026-01-15
**Deciders:** @Prime, @Architect
**Supersedes:** [ADR-002](./ADR-002-base-membrane-pattern.md) — BaseMembrane Pattern (retrospective)
## Decision

All B-OS organs **must** inherit `BaseMembrane`, defined in:

```
nucleus/Z-Microkernel/organs/base_membrane.py
```

`BaseMembrane` implements `IOrgan` and provides:

| Feature | Implementation detail |
|---------|----------------------|
| **Organ identity** | `organ_name` derived from `metadata_path`; `organ_id` as UUID |
| **Data directory** | Auto-creates `organs/D-Domain/data/` on init |
| **Metabolic tax** | `_deduct_metabolic_tax(amount)` — debits EU via `D-Economy` lazily loaded coordinator (`# noqa: PLC0415`) |
| **Sandbox validation** | `MembraneValidator` + `TriggerEngine` checked on every `handle()` call |
| **Audit logging** | `AuditLogger` records spec loads, action invocations, and security violations |
| **Lifecycle** | `initialize()` and `shutdown()` implementations from `IOrgan` |
| **Energy tracking** | `energy_consumed` accumulates per-organ EU spend |

The membrane system is a class-level singleton, initialized once at daemon start:

```python
BaseMembrane.initialize_membrane_system(
    validator=MembraneValidator(),
    trigger_engine=TriggerEngine(validator),
    audit_logger=AuditLogger(),
    spec_paths=["nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md"],
)
```

**Never instantiate `BaseMembrane` directly.** It is an abstract base with no
`handle()` implementation — direct instantiation produces a non-functional stub.

The canonical import path is:

```python
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Domain/organs/my_organ.py")
```
## Consequences

### Positive
- Uniform lifecycle: all organs support `initialize()` / `shutdown()` / `handle()`
- Automatic EU accounting — no organ can skip metabolic cost charging
- Organ introspection is consistent across all domains
- `MembraneValidator` spec enforcement is universal
- Test conftest stubs a single class to isolate any domain

### Negative
- All organs incur `BaseMembrane.__init__` overhead (UUID generation, path parsing,
  directory check) even when running in test environments
- The Economy coordinator is loaded lazily but the import exists in
  `base_membrane.py`, creating a soft coupling to `D-Execution` at runtime
- Developers who copy organ templates without the `super().__init__()` call bypass
  the initialization silently (no runtime error until `energy_consumed` is accessed)

---

## Alternatives Considered

**Mixin classes per concern**: Separate `MetabolicMixin`, `AuditMixin`,
`LifecycleMixin`. Rejected: forces organ authors to assemble their own base,
inviting inconsistency and missing combinations.

**Protocol / duck typing only**: Define `IOrgan` as a `typing.Protocol` with no
base class enforcement. Rejected: cannot inject cross-cutting behaviour (EU
deduction, audit logging) without inheritance or decorator wrapping every organ
method.

**Decorator-based sandbox**: `@sandboxed` function decorator applied to
`handle()`. Considered as a complement; not adopted as a replacement because it
cannot enforce initialization-time setup (data directories, audit logger wiring).
