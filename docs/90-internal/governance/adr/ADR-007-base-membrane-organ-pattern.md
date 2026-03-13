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
Status: Accepted
Supersedes: ADR-002
Layer: L3
Phase: 6-9
Date: 2026-01-15
Authority: '@Prime, @Architect'
Summary: All B-OS organs must inherit BaseMembrane; never instantiate BaseMembrane directly. The base class enforces metabolic tax, sandbox validation, lifecycle management, and audit logging.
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

---

## Context

As B-OS accumulated more domain organs (`D-Execution`, `D-Memory`, `D-Economy`,
`D-Gateway`, `D-Immunity`, `D-Logos`, etc.), duplicated concerns appeared across
implementations: each organ independently tracked its own state, managed data
directories, implemented ad-hoc health checks, and inconsistently charged energy
units (EU). There was no uniform way to introspect "what organs are alive" or
enforce system-wide policies like metabolic taxation or audit logging.

Additionally, the microkernel needed a contract it could depend on for lifecycle
management (`initialize()`, `shutdown()`) and sandboxed execution without knowing
the concrete organ type.

---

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

---

## Rationale

**Uniformity**: Every organ exposes the same introspection surface. The
microkernel can call `organ.initialize()`, `organ.shutdown()`, and charge EU
without knowing the concrete type.

**Non-bypassable enforcement**: Metabolic tax and sandbox validation live in
`BaseMembrane.handle()` and cannot be skipped by subclasses that forget to
implement them — the base executes them before delegating.

**Testability**: Unit tests (e.g., `tests/unit/organs/D-Execution/conftest.py`)
stub `BaseMembrane` as a minimal class without importing the full microkernel.
This keeps domain test suites isolated. Tests in
`tests/unit/organs/D-Memory/test_memory_coverage_boost.py` verify the full
inheritance sweep via `TestBaseMembraneSweep`.

**Data locality**: The auto-created `data/` directory convention is enforced
implicitly — any organ following the standard `organs/D-Domain/organs/file.py`
path gets its directory created on first instantiation.

---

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
