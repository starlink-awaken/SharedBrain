---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Layer Dependency Architecture

**Date:** 2026-03-26
**Status:** Active Rule
**Source:** `AGENTS.md` § Layer dependency + `analysis/reviews/architecture-layer-review.md`

---

## Layer Hierarchy

```
organs/D-*   →   nucleus/Z-Microkernel   →   nucleus/Z-Core   →   nucleus/Z-Spore
(business)        (routing)                   (law)                (genome)
```

Dependency flows **downward only**. No reverse imports. Each layer is owned by exactly one concern:

| Layer | Path | Responsibility |
|-------|------|---------------|
| **Z-Spore** | `nucleus/Z-Spore/` | Single Source of Truth — genome, DNA, archetypes, BaseMembrane bootstrap |
| **Z-Core** | `nucleus/Z-Core/` | Absolute governance — axioms, intent, law (L0–L2), RFC process |
| **Z-Microkernel** | `nucleus/Z-Microkernel/` | Runtime orchestration — EventBus, RPC routing, organ registry, worker orchestration |
| **D-Organs** | `organs/D-*/` | Business logic domains — one concern per organ |

---

## Z-Spore — Genome Layer

**Path:** `nucleus/Z-Spore/`

The foundational seed layer. Everything else depends on it; it depends on nothing below it.

**Contents:**
- `dna/` — core genes, system ontology
- `archetypes/` — best-practice blueprints
- `engine/` — bootstrap, distillers, validators
- `init/base_membrane.py` — primary BaseMembrane implementation
- `membrane/` — MembraneValidator, TriggerEngine, AuditLogger

**Allowed imports:**
- Z-Spore may **not** import any `organs/D-*` module
- Limited exception: single lazy-load of `Coordinator` from D-Execution (`ARCH-02`) via `importlib`
- Currently imports `nucleus.interfaces.bos_uri` and `nucleus.interfaces.IOrgan` — **documented as a known violation** (see CR-1 in `analysis/reviews/architecture-layer-review.md`)

---

## Z-Core — Governance Layer

**Path:** `nucleus/Z-Core/`

Absolute authority above all organs. Not involved in business logic.

**Contents:**
- `L0-Genome/` — immutable axioms and physics rules
- `L1-Intent/` — strategy, roadmap
- `L2-Law/` — cross-domain constitution, RFC mechanism
- `path_resolver.py` — canonical path resolution

**Allowed imports:**
- Read-only access: all agents
- Write access: `@Prime` only
- Evolution: via RFC process with `@Prime` approval

**Rule:** Z-Core must have **no dependencies** on Z-Microkernel or any `organs/D-*` module.

---

## Z-Microkernel — Runtime Kernel

**Path:** `nucleus/Z-Microkernel/`

Runtime orchestration engine. Provides async EventBus, organ registry, RPC routing, and infrastructure services.

**Contents:**
- `organs/` — kernel-organ bridge (event_bus, event_router, uri_router)
- `orchestrator/` — task and worker orchestration
- `infrastructure/` — fs_watcher, storage
- `gateways/` — gateway implementations
- `mesh/` — node mesh, distributed coordination
- `syscall/` — system call abstractions
- `utilities/` — general utilities
- `engine/` — core execution engine

**Allowed imports:**
- `nucleus.Z_Core.*`
- `nucleus.Z_Spore.engine.*`
- `nucleus.interfaces.*`

**Prohibited imports:**
- Any `organs/D-*` module (except through BOS-URI bridge)

---

## D-Organs — Business Logic

**Path:** `organs/D-*/`

Business logic domains, each with a single focused concern.

**Allowed imports:**
- `nucleus/Z-Microkernel/*` — preferred communication path
- `nucleus.Z_Microkernel.*` — via Z-Microkernel bridge
- BOS-URI calls (`bos://`) for cross-organ communication

**Prohibited imports (by architecture rule):**
- `nucleus.interfaces.*` directly (should go through Z-Microkernel)
- `nucleus.Z_Core.*` directly (Z-Core is read-only governance)
- `nucleus.Z_Spore.*` directly (Z-Spore is SSOT genome)
- Any `organs/D-*` from a different domain (use BOS-URI instead)

**Known violations:** See CR-3 in `analysis/reviews/architecture-layer-review.md` — multiple D-organs currently import `nucleus.interfaces.bos_uri` directly instead of routing through Z-Microkernel.

---

## nucleus.interfaces — Protocol & Interface Layer

**Path:** `nucleus/interfaces/`

Shared protocol definitions used across layers. **Currently undocumented** in the formal layer dependency section of `AGENTS.md`.

**Contents:**
- `bos_uri.py` — BOS-URI routing primitives (`BOSUri`, `_TRACE_CONTEXT`)
- `synapse.py` — inter-organ message contracts (`MessageEnvelope`, `Receipt`)
- `plugin_interface.py` — plugin system contracts
- `possession.py` — session management (`PossessionSession`)
- `managed_connection.py` — DB connection utilities
- `base_membrane.py` — `IBaseMembrane` ABC (interface only)
- `swarm.py` — swarm contracts (`WorkerBundle`)
- Additional protocol modules

**Status:** Treated as a shared foundation layer but **not formally documented** as such. Referenced as importable by Z-Microkernel per its own `AGENTS.md`, but violates the root layer rule that says organs should only import through Z-Microkernel.

**Recommendation:** Document `nucleus/interfaces/` as the "Protocol & Interface Definition Layer" — accessible by all layers above Z-Spore — or migrate key interfaces into their canonical owning layers (e.g., `IOrgan` → Z-Spore, `BOSUri` → Z-Core).

---

## Import Decision Tree

```
Who am I?
│
├─ Z-Spore
│   └─ Only read DNA/archetypes. No imports from below.
│
├─ Z-Core
│   └─ Law and governance. No runtime dependencies.
│
├─ Z-Microkernel
│   ├─ YES: nucleus.Z_Core.*
│   ├─ YES: nucleus.Z_Spore.engine.*
│   ├─ YES: nucleus.interfaces.*
│   └─ NO:  organs/D-*
│
└─ organs/D-*
    ├─ YES: nucleus.Z_Microkernel.* (preferred)
    ├─ YES: bos:// URI calls (cross-organ)
    ├─ NO:  nucleus.interfaces.* (must route through Z-Microkernel)
    ├─ NO:  nucleus.Z_Core.* (Z-Core is read-only)
    ├─ NO:  nucleus.Z_Spore.* (Z-Spore is SSOT)
    └─ NO:  other organs/D-* (must use BOS-URI)
```

---

## Layer Dependency Diagram (Architectural Intent)

```
┌──────────────────────────────────────────────────────────────────┐
│                      nucleus/Z-Spore (SSOT)                      │
│   dna/ · archetypes/ · engine/ · init/ · membrane/               │
│   Self-bootstrap. Genome layer. No imports from below.            │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ read DNA / archetype definitions
┌─────────────────────────────────▼────────────────────────────────┐
│                   nucleus/Z-Microkernel (Runtime)                  │
│   EventBus · organ registry · RPC routing · workers              │
│   Imports: Z_Core.*, Z_Spore.engine.*, nucleus.interfaces.*       │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ enforces Z-Core laws
┌─────────────────────────────────▼────────────────────────────────┐
│                      nucleus/Z-Core (Law)                        │
│   L0-Genome · L1-Intent · L2-Law · path_resolver                 │
│   Read-only governance. No runtime dependencies.                  │
└─────────────────────────────────┬────────────────────────────────┘
                                  │ business logic
┌─────────────────────────────────▼────────────────────────────────┐
│                       organs/D-* (Business)                       │
│   D-Execution · D-Governance · D-Immunity · D-Harvest · etc.     │
│   Must route through Z-Microkernel. Use bos:// for cross-organ.  │
└──────────────────────────────────────────────────────────────────┘

          ↑ (reference only, not import)
          │
┌─────────▼────────────────────────────────────────────────────────┐
│                    nucleus/interfaces/                            │
│   bos_uri · synapse · plugin_interface · possession · etc.       │
│   Protocol definitions. Shared by all runtime layers.             │
└──────────────────────────────────────────────────────────────────┘
```

---

## Current Violations

See `analysis/reviews/architecture-layer-review.md` for full audit results.

| ID | Severity | Issue |
|----|----------|-------|
| CR-1 | Critical | Z-Spore imports `nucleus.interfaces.bos_uri` and `nucleus.interfaces.IOrgan` |
| CR-2 | Critical | Z-Microkernel imports `nucleus.interfaces.*` extensively |
| CR-3 | Critical | D-organs directly import `nucleus.interfaces.*` instead of routing through Z-Microkernel |
| CR-4 | Critical | Z-Microkernel re-exports Z-Spore classes (shim pattern, documented intent) |
| MA-4 | Major | D-Execution imports `nucleus.shared.contracts.*` directly |
| MA-5 | Major | Z-Spore has lazy-load import of D-Execution coordinator (ARCH-02 exception) |

---

## References

- `AGENTS.md` § Layer dependency
- `docs/20-architecture/40-vnext-layer-model.md`
- `analysis/reviews/architecture-layer-review.md`
