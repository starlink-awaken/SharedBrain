# Nucleus Architecture

**Date:** 2026-03-25
**Status:** Overview
**Deciders:** Phase 5 Team

---

## Overview

The `nucleus/` directory provides the foundational infrastructure layer beneath all D-organs. It is organized into three sub-systems:

| Sub-system | Path | Role |
|------------|------|------|
| **Z-Core** | `nucleus/Z-Core/` | Absolute governance layer — defines system axioms, intent, and law |
| **Z-Microkernel** | `nucleus/Z-Microkernel/` | Runtime orchestration — event bus, organ registry, RPC routing |
| **Z-Spore** | `nucleus/Z-Spore/` | Lifecycle seed — Single Source of Truth (SSOT), DNA, archetypes |

---

## Z-Core — Governance Layer (L0–L2)

**Path:** `nucleus/Z-Core/`

Absolute authority layer above all D-organs. Not involved in business logic.

```
Z-Core/
├── L0-Genome/         # Genome layer — immutable axioms and physics rules
│   └── rules/         # Meta-rules
├── L1-Intent/         # Intent layer — strategy, roadmap, long-term direction
│   ├── HIVE_WISDOM.md
│   ├── COMPUTE_FRAMEWORK.md
│   └── rules/
├── L2-Law/            # Law layer — cross-domain constitution, governance protocols
│   └── rules/         # RFC mechanism, standards
└── ACT-env.yaml       # Environment configuration
```

**Access Control:**
- Read: all agents
- Write: `@Prime` only
- Evolution: via RFC process with `@Prime` approval

---

## Z-Microkernel — Runtime Kernel

**Path:** `nucleus/Z-Microkernel/`

Runtime orchestration engine. Provides async event bus, organ registry, worker orchestration, RPC routing, and infrastructure services.

```
Z-Microkernel/
├── organs/              # Kernel-organ bridge implementations (event_bus, event_router, etc.)
├── orchestrator/        # Task and worker orchestration
│   └── workers/         # CopilotWorker, GeminiWorker, OpencodeWorker, KiroAdapter
├── infrastructure/       # fs_watcher, storage
├── gateways/            # Gateway implementations
├── mesh/               # Node mesh / distributed coordination
├── storage/            # Persistent storage adapters
├── engine/             # Core execution engine
├── syscall/            # System call abstractions
├── resources/          # Resource management
├── utilities/          # General utilities
├── data/              # Kernel data
└── __init__.py         # Exports EventBus singleton, organ registry
```

**Key Public API:**

```python
from nucleus.Z_Microkernel import EventBus, get_organ_registry

# Async pub-sub for loose coupling across all organs
event_bus = EventBus.get_instance()
await event_bus.publish(BosEvent(...))
event_bus.subscribe(EventType.MEMORY_WRITTEN, handler)
```

---

## Z-Spore — Lifecycle Seed & SSOT

**Path:** `nucleus/Z-Spore/`

Single Source of Truth for the entire system. Contains DNA definitions, archetype blueprints, and the bootstrap engine.

```
Z-Spore/
├── dna/               # 20+ core genes — system ontology and physics rules
├── archetypes/        # 100+ blueprints — best practices across lifecycles
├── engine/           # 34 Python modules — system动力 (bootstrap, distiller, validators, workers)
├── init/
│   └── base_membrane.py   # BaseMembrane with physical sandbox (sys.addaudithook)
├── membrane/         # Membrane protocol (MembraneValidator, TriggerEngine, AuditLogger)
├── bootstrap.py      # Genesis entry point — the only physical bootstrap
└── gene_stitcher.py  # MEMRL Q-strategy → RFC autonomous evolution pipeline bridge
```

**Key Mechanisms:**
- **Physical Self-Consistency:** Relative symlinks keep kernel organs synchronized with the seed in real-time
- **Reverse-Transcription:** `ArchetypeDistiller` auto-extracts good runtime logic and backfills `archetypes/`
- **Iron Sandbox:** `sys.addaudithook` audit — all `BaseMembrane` organs run in a controlled environment

---

## Nucleus in the PCMA Loop

```
┌─────────────────────────────────────────────┐
│                 Z-Spore (Seed/SSOT)         │  ← System bootstrap + archetype registry
│  bootstrap.py → gene_stitcher → archetypes  │
└────────────────────┬────────────────────────┘
                     │ read DNA / archetype definitions
┌────────────────────▼────────────────────────┐
│             Z-Microkernel (Runtime)           │  ← EventBus, RPC, orchestration
│  EventBus.publish() / ExecutionCoordinator   │
└────────────────────┬────────────────────────┘
                     │ enforces Z-Core laws
┌────────────────────▼────────────────────────┐
│               Z-Core (Governance)            │  ← Axioms, intent, RFC process
│  L0-Genome / L1-Intent / L2-Law             │
└─────────────────────────────────────────────┘
```

**Relationship:**
- Z-Spore seeds and bootstraps the system; D-Genesis writes evolved archetypes back to it
- Z-Microkernel is the runtime engine; all D-organs depend on its EventBus
- Z-Core provides constitutional governance; all D-organs must comply with L2-Law rules
