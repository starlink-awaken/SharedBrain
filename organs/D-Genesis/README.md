---
Type: Domain
Status: Production
Version: 2.0.0
Owner: '@Prime'
Layer: L3
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: 'D-Genesis domain — organ lifecycle management, genesis bootstrap, and evolution orchestration.'
Tags:
  - genesis
  - domain
  - lifecycle
Authority: organs/D-Genesis/AGENTS.md
---

# D-Genesis — 创世引导域 (Genesis Bootstrap Domain)

> **One-line purpose:** Manages the full lifecycle of B-OS organs — from class registration through
> incubation to graceful disposal — while providing the evolutionary scaffolding the system needs
> to grow new capabilities safely.

---

## Table of Contents

1. [OrganIncubator](#organincubator)
2. [State Machine](#state-machine)
3. [Quick-Start Usage](#quick-start-usage)
4. [Other Organs](#other-organs)
5. [Running Tests](#running-tests)

---

## OrganIncubator

`OrganIncubator` is the central lifecycle manager for the D-Genesis domain.

**Responsibilities:**

| # | Responsibility | Method |
|---|---------------|--------|
| 1 | **Register** organ classes with optional metadata | `register(organ_id, cls, metadata)` |
| 2 | **Instantiate** organs, calling `initialize()` if exposed | `incubate(organ_id, **kwargs)` |
| 3 | **Validate** organ health via `describe()` / `validate_internal_state()` | `health_check(organ_id)` |
| 4 | **List** all registered organs as serialisable dicts | `list_organs()` |
| 5 | **Dispose** organs cleanly, calling `stop()` / `dispose()` hooks | `dispose(organ_id)` |
| 6 | **Track** current lifecycle state per organ | `get_status(organ_id)` |

---

## State Machine

```
                     register()
  [start] ──────────────────────────► REGISTERED
                                           │
                                  incubate()│
                                           ▼
                                      INITIALIZING
                                      /          \
                     success ────────/            \──────── exception
                                    ▼                       ▼
                                 RUNNING                  FAILED
                                    │
                           dispose()│
                                    ▼
                                 STOPPED
                                    │
                           (hooks called)│
                                    ▼
                                 DISPOSED

  • FAILED can occur from INITIALIZING (constructor or initialize() raises)
  • FAILED can occur from RUNNING (dispose() raises)
  • DISPOSED is terminal — the instance is released
  • dispose() is idempotent: DISPOSED → DISPOSED returns True
```

**`OrganState` values:**

| State | Meaning |
|-------|---------|
| `REGISTERED` | Class registered, not yet instantiated |
| `INITIALIZING` | Constructor + `initialize()` running (transient) |
| `RUNNING` | Organ is live and healthy |
| `STOPPED` | Stop hooks have been called (intermediate, pre-dispose) |
| `FAILED` | An exception occurred; organ unusable |
| `DISPOSED` | Fully cleaned up; descriptor retained for audit |

---

## Quick-Start Usage

```python
from organs.D_Genesis.organs.organ_incubator import OrganIncubator, OrganState


# 1. Define your organ class (any class works)
class MyService:
    def __init__(self, port: int = 8080) -> None:
        self.port = port

    def initialize(self) -> None:
        """Called automatically by incubate() — run startup logic here."""
        print(f"MyService listening on port {self.port}")

    def stop(self) -> None:
        print("MyService stopping")

    def dispose(self) -> None:
        print("MyService cleaned up")

    def describe(self) -> str:
        return f"MyService(port={self.port})"


# 2. Create the incubator
incubator = OrganIncubator()

# 3. Register the class (not an instance!)
incubator.register("my_service", MyService, metadata={"version": "1.0"})

# 4. Incubate — instantiates + calls initialize()
service = incubator.incubate("my_service", port=9090)
assert incubator.get_status("my_service") == OrganState.RUNNING

# 5. Health check
health = incubator.health_check("my_service")
print(health)
# → {'organ_id': 'my_service', 'state': 'running', 'healthy': True, 'details': "describe()='MyService(port=9090)'"}

# 6. List all organs
for entry in incubator.list_organs():
    print(entry["organ_id"], entry["state"])

# 7. Dispose
incubator.dispose("my_service")
assert incubator.get_status("my_service") == OrganState.DISPOSED
```

---

## Other Organs

| File | Purpose |
|------|---------|
| `archetype_extractor.py` | Extracts reusable archetypes from existing assets |
| `archetype_writer.py` | Persists archetype definitions to the DNA seed store |
| `assembler.py` | Assembles organ composites from component parts |
| `autonomous_evolver.py` | Self-directed evolution loop for organ improvement |
| `crystallization_gate.py` | Gate that finalises and locks evolved structures |
| `evolution_forge.py` | Forge for controlled mutation and recombination |
| `exploration_engine.py` | Explores the solution space during evolution |
| `gene_stitcher.py` | Stitches gene fragments into coherent sequences |
| `learning_orchestrator.py` | Orchestrates multi-step learning cycles |
| `life_compiler.py` | Compiles life-cycle definitions into executable plans |
| `meta_learning_engine.py` | Meta-learning loop — learns how to learn |
| `performance_scorer.py` | Scores organ performance against fitness criteria |
| `phagocyte.py` | Assimilates legacy assets into the SSOT membrane |
| `primordial_toolkit.py` | Low-level utilities shared across genesis organs |
| `refactoring_engine.py` | Applies structured refactoring plans |
| `reinforcement_learning_engine.py` | RL-based self-improvement engine |

### State databases

| File | Canonical path | Purpose |
|------|----------------|---------|
| `learning_orchestrator.py` | `data/db/organs/genesis/learning_orchestrator.db` | Learning orchestrator state, tasks, policies and sessions |

---

## Running Tests

```bash
# All D-Genesis tests (170+ cases)
python3 -m pytest tests/unit/organs/D-Genesis/ -q --timeout=30

# OrganIncubator specifically
python3 -m pytest tests/unit/organs/D-Genesis/test_organ_incubator.py \
                  tests/unit/organs/D-Genesis/test_organ_incubator_extended.py -v
```
