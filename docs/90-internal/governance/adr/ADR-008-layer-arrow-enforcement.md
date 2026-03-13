---
Type: ADR
Status: Accepted
Layer: L2
Phase: 6-9
Date: 2026-01-15
Authority: '@Prime, @Architect'
Summary: Import arrows must flow strictly organs→microkernel→core→spore. No reverse imports. Cross-domain calls within organs use lazy imports guarded by `# noqa: PLC0415`.
Tags:
  - layer-architecture
  - import-discipline
  - dependency-inversion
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



# ADR-008: Layer Arrow Enforcement (organs → microkernel → core → spore)

**Status:** Accepted
**Date:** 2026-01-15
**Deciders:** @Prime, @Architect
**Supersedes:** [ADR-001](./ADR-001-layer-dependency-arrow.md) — Layer Dependency Arrow (retrospective)

---

## Context

B-OS has a four-layer nucleus:

```
organs/          ← L4: domain implementations (D-Execution, D-Memory, …)
nucleus/Z-Microkernel/   ← L3: routing, scheduling, base membrane
nucleus/Z-Core/          ← L2: interfaces, laws, authority chain
nucleus/Z-Spore/         ← L1: genome, bootstrap, archetypes
```

Early development allowed free imports between layers. Circular imports began
appearing: `base_membrane.py` importing from `D-Execution`, `D-Execution`
importing from `base_membrane`, tests requiring full daemon initialisation just
to import a single organ. Import-time coupling made unit tests slow and brittle.

The system also needed a lint-enforced rule, not just a convention, because
review fatigue meant convention drift went unnoticed.

---

## Decision

**The single-direction rule:**

```
organs  →  Z-Microkernel  →  Z-Core  →  Z-Spore
```

Higher layers (organs) may import lower layers (microkernel). Lower layers
**must not** import from higher layers at module load time.

### Rule 1 — Module-level imports respect the arrow

`Z-Spore` does not import from `Z-Microkernel` or `organs`.
`Z-Microkernel` does not import from `organs` at module level.
`Z-Core` (interfaces, laws) does not import from `Z-Microkernel` or `organs`.

### Rule 2 — Cross-domain organ imports use lazy guards

When an organ in one domain needs a type from another domain (unavoidable for
runtime integration), the import is **deferred to function/method scope**:

```python
# Cross-domain lazy import — ARCH-02 compliant
from organs.D_Economy.organs.energy_ledger import EnergyLedger  # noqa: PLC0415

# Or with TYPE_CHECKING guard for pure type hints:
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from organs.D_Governance.organs.thinking_paths import ThinkingPath
```

The `# noqa: PLC0415` suppressor marks every intentional cross-domain import,
making them grep-auditable: `grep -r "PLC0415" organs/` surfaces all boundary
crossings at once.

### Rule 3 — Z-Microkernel may lazy-import upward for runtime coordination

`base_membrane.py` loads the `D-Execution` Coordinator lazily at call time,
not at module import time:

```python
def _load_coordinator_class():
    """Lazy-load Coordinator from D-Execution (single crossing point — ARCH-02 compliant)."""
    try:
        from organs.D_Execution.organs.execution_coordinator import Coordinator  # noqa: PLC0415
        return Coordinator
    except ImportError:
        return None
```

This single function is the **only** upward crossing point in `base_membrane.py`
and is documented as `ARCH-02 compliant`.

### Rule 4 — `TYPE_CHECKING` guards for type-hint-only cross-domain references

Two governance auditors illustrate the pattern:

```python
# bin/devtools/governance/auditors/policy_auditor.py
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from nucleus.interfaces import SomeCoreType
```

These imports are erased at runtime (never execute) and exist only for IDE
type checking and mypy/pyright analysis.

---

## Rationale

**Prevents circular imports**: If `Z-Microkernel` imported `organs` at module
level, and `organs` imported `Z-Microkernel`, Python's import system would
raise `ImportError` or produce partially initialised modules. The layer arrow
rule makes this structurally impossible.

**Unit test isolation**: Domain tests in `tests/unit/organs/D-Execution/` can
import a single organ file without triggering the full microkernel initialization.
`conftest.py` stubs only `BaseMembrane`; no other layers are loaded.

**Audit trail**: Every deliberate boundary crossing is tagged `# noqa: PLC0415`,
creating a machine-readable index of all cross-domain dependencies. The
governance tooling in `bin/devtools/governance/` can scan these to produce
dependency graphs.

**Future extractability**: Because each layer only depends on layers below it,
any layer can in principle be extracted into a separate package without
modifying its dependents.

---

## Consequences

### Positive
- Import graph is acyclic at module load time
- `grep -r "PLC0415" organs/` produces a full cross-domain dependency audit
- Unit tests are fast — no domain triggers full daemon boot
- Ruff/pylint rule `PLC0415` enforced in CI; violations surface immediately
- Domains are independently testable and potentially independently deployable

### Negative
- Lazy imports defer `ImportError` to runtime — a missing cross-domain dependency
  fails at first call, not at startup
- `# noqa: PLC0415` suppressor can be applied carelessly to bypass the rule
- Developers must consciously choose between `TYPE_CHECKING` guard (type-only)
  vs lazy function-scope import (runtime), adding cognitive overhead

---

## Alternatives Considered

**No import restrictions**: The original state. Led to circular imports and
test suites that required standing up the full daemon.

**Package-level `__init__.py` re-exports only**: Restricting cross-domain
access to what's re-exported from a domain's public `__init__.py`. Partially
adopted but insufficient — lazy runtime imports still needed for optional
integrations (e.g., EU deduction when Economy domain is available).

**Dependency injection framework**: Pass all cross-domain dependencies via
constructor injection, eliminating runtime imports entirely. Considered for
a future refactor; deferred because it requires significant organ interface
changes and the lazy-import pattern is sufficient for current scale.
