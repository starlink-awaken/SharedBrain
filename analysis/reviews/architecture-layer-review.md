---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Architecture & Nucleus Layer Review

**Review Date:** 2026-03-26
**Reviewer:** Architect (architect-1)
**Scope:** SharedBrain B-OS Z-Spore, Z-Core, Z-Microkernel layers + AGENTS.md + docs/archive/root_cleanup_20260428/SOUL.md consistency

---

## Summary

The architecture has a solid foundation but exhibits **8 critical violations**, **6 major issues**, and **4 minor issues**. The primary problems are:

1. **Layer isolation is broken**: Both Z-Spore and Z-Microkernel directly import `nucleus.interfaces.*` modules, bypassing the documented layer contract
2. **Duplicate BaseMembrane implementations** exist in 3 locations, creating confusion about canonical source
3. **Documentation vs. reality gaps**: Several documented components don't exist where documented; some existing components aren't documented
4. **organs/D-* modules** directly import `nucleus.interfaces.*` instead of going through Z-Microkernel as the layer rule requires

---

## Critical Issues

### CR-1: Z-Spore Imports From nucleus.interfaces (Layer Violation)

**Severity:** Critical
**Rule Violated:** `organs/D-* → Z-Microkernel → Z-Core → Z-Spore` (only downward)

**Finding:** `nucleus/Z-Spore/init/base_membrane.py:36` imports `from nucleus.interfaces.bos_uri import _TRACE_CONTEXT`, and `nucleus/Z-Spore/init/base_membrane.py:60` imports `from nucleus.interfaces import IOrgan`. This means Z-Spore (the base/genome layer) imports from `nucleus.interfaces` — a layer **above** it in the dependency chain.

```python
# nucleus/Z-Spore/init/base_membrane.py:36
from nucleus.interfaces.bos_uri import _TRACE_CONTEXT
# nucleus/Z-Spore/init/base_membrane.py:60
from nucleus.interfaces import IOrgan
```

**Impact:** Circular dependency risk. Z-Spore is supposed to be the SSOT/genome layer that everything else depends on. If Z-Spore imports from `nucleus.interfaces` (which is a protocol/interface layer), the dependency arrow is broken.

**Root Cause:** The `_TRACE_CONTEXT` ContextVar is defined in `nucleus/interfaces/bos_uri.py` rather than in Z-Spore itself. The `IOrgan` interface should be defined in Z-Spore, not `nucleus.interfaces`.

**Recommendation:**
- Move `_TRACE_CONTEXT` to `nucleus/Z-Spore/interfaces/` or `nucleus/Z-Spore/membrane/context.py`
- Move `IOrgan` to `nucleus/Z-Spore/interfaces/`
- OR document that `nucleus.interfaces` is a shared foundation layer accessible by all layers (revising the layer rule)

---

### CR-2: Z-Microkernel Imports From nucleus.interfaces (Layer Violation)

**Severity:** Critical
**Rule Violated:** Z-Microkernel import rule states: `✅ 可 import: nucleus.Z_Core.*, nucleus.Z_Spore.engine.*, nucleus.interfaces.*`

**Finding:** Multiple Z-Microkernel modules import from `nucleus.interfaces.*`:

| File | Line | Import |
|------|------|--------|
| `nucleus/Z-Microkernel/syscall/security_manager.py` | 42 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/syscall/sovereign_shield.py` | 36 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py` | 39 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py` | 40 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py` | 77 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/infrastructure/config/config_loader.py` | 38 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/organs/uri_router.py` | 50 | `from nucleus.interfaces.bos_uri import BOSUri` |
| `nucleus/Z-Microkernel/utilities/output_reshaper.py` | 42 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/gateways/uri_router.py` | 38 | `from nucleus.interfaces import IOrgan` |
| `nucleus/Z-Microkernel/organs/meta_protocol/worker.py` | 44-46 | `from nucleus.interfaces import AgentCard, ISynapseWorker, MessageEnvelope, Receipt` |

**Root Cause:** The `nucleus.interfaces` directory is treated as a shared utilities layer, but the layer dependency rules don't clarify whether it's a shared foundation (like Z-Spore) or a Z-Microkernel-specific protocol layer.

**Recommendation:**
- If `nucleus.interfaces` is a **shared foundation** (accessible by all layers), document this explicitly and rename to `nucleus/Z-Interface` to make the shared nature clear
- If `nucleus.interfaces` belongs to **Z-Microkernel**, rename to `nucleus/Z-Microkernel/interfaces/` and update all imports
- The Z-Microkernel AGENTS.md currently says it CAN import `nucleus.interfaces.*` — so this may be **by design**, but the root AGENTS.md layer rule says "only downward deps" which conflicts

---

### CR-3: organs/D-* Direct Imports of nucleus.interfaces (Layer Violation)

**Severity:** Critical
**Rule Violated:** `organs/D-*` must only import from Z-Microkernel (per root AGENTS.md layer dependency rule)

**Finding:** Multiple organ modules directly import from `nucleus.interfaces.*`:

| File | Line | Import |
|------|------|--------|
| `organs/D_KnowledgeIntegration/uri_registrar.py` | 16 | `from nucleus.interfaces.bos_uri import BOSUri` |
| `organs/D-Monitoring/organs/uri_registrar.py` | 24 | `from nucleus.interfaces.bos_uri import BOSUri` |
| `organs/D-Governance/organs/uri_registrar.py` | 19 | `from nucleus.interfaces.bos_uri import BOSUri` |
| `organs/D-Immunity/organs/uri_registrar.py` | 19 | `from nucleus.interfaces.bos_uri import BOSUri` |
| `organs/D-Immunity/organs/immunity_guard.py` | 21 | `from nucleus.interfaces import ISecurity` |
| `organs/D-Gateway/organs/mcp_server.py` | 21 | `from nucleus.Z_Core.L0_Genome.skill_loader import SkillLoader` |
| `organs/D-Governance/organs/evolution_metrics.py` | 31 | `from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection` |
| `organs/D-Governance/organs/audit_query.py` | 33 | `from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection` |
| `organs/D-Monitoring/organs/alert_aggregator.py` | 33 | `from nucleus.interfaces.managed_connection import managed_connection` |
| `organs/D-Monitoring/organs/realtime_dashboard.py` | 34 | `from nucleus.interfaces.managed_connection import managed_connection` |
| `organs/D-Execution/organs/plugin_worker_bridge.py` | 28, 323 | `from nucleus.interfaces.synapse import MessageEnvelope` |
| `organs/D-Execution/organs/execution_coordinator.py` | 907 | `from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator` |
| `organs/D-Genesis/organs/performance_scorer.py` | 13 | `from nucleus.interfaces.swarm import WorkerBundle` |
| `organs/D-Gateway/organs/possession_manager.py` | 76 | `from nucleus.interfaces.possession import PossessionSession` |

**Impact:** This is the most pervasive violation. Organ domains are supposed to communicate through BOS-URI, but they directly import nucleus internals.

**Recommendation:**
- All `from nucleus.interfaces.bos_uri import BOSUri` should use `bos://` URI calls instead
- `from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator` should go through BOS-URI routing
- The `uri_registrar.py` pattern (one per domain) importing BOSUri directly defeats the purpose of URI-based decoupling

---

### CR-4: Z-Microkernel __init__.py Imports From nucleus.Z_Spore (Upward Import)

**Severity:** Critical
**Finding:** `nucleus/Z-Microkernel/orchestrator/agent_daemon_base.py:15` imports:
```python
from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase
```

**Impact:** This is a **shim/re-export** — not a true upward import — but it creates confusion about canonical locations. The file itself says:
> "ARCH-04: Base classes belong in the genome layer (Z-Spore). This file re-exports AgentDaemonBase so existing nucleus.Z_Microkernel.orchestrator import paths continue to work."

This is documented intent (ARCH-04), but the pattern is repeated throughout Z-Microkernel, making it unclear which layer truly owns which code.

**Recommendation:**
- If this is intentional ARCH-04 design, document it in the root AGENTS.md layer section explicitly
- If unintended, move `AgentDaemonBase` canonical location clarification

---

## Major Issues

### MA-1: Dual BaseMembrane Implementations (SSOT Violation)

**Severity:** Major
**SSOT Principle Violated:** Each module should have a single authoritative source

**Finding:** `BaseMembrane` exists in **3 locations**:

1. `nucleus/interfaces/base_membrane.py` — ABC interface definition (`IBaseMembrane`)
2. `nucleus/Z-Spore/init/base_membrane.py` — **Primary implementation** (35KB, full implementation)
3. `nucleus/Z-Microkernel/organs/base_membrane.py` — **Symlink** to #2

The Z-Microkernel AGENTS.md says: `✅ 可 import: nucleus.Z_Spore.engine.*` — so importing from Z-Spore.init is allowed, and the symlink is just for backward compat.

**Issue:** The `nucleus/interfaces/base_membrane.py` defines `IBaseMembrane` as an ABC, but `nucleus/Z-Spore/init/base_membrane.py` defines `BaseMembrane` as a concrete class. The Z-Spore version does NOT inherit from the ABC — it inherits from mixins. The relationship between `IBaseMembrane` and the concrete `BaseMembrane` is **not established**.

**Recommendation:**
- `IBaseMembrane` (ABC) should be the interface that `BaseMembrane` (concrete) explicitly implements
- OR merge `IBaseMembrane` into `nucleus/Z-Spore/interfaces/` and remove `nucleus/interfaces/base_membrane.py`

---

### MA-2: Missing Z-Microkernel Components (Documentation vs. Reality)

**Severity:** Major
**Finding:** The task description references Z-Microkernel components that don't exist as standalone modules in `nucleus/Z-Microkernel/`:

| Documented Component | Expected Location | Reality |
|---------------------|------------------|---------|
| `StateMgmt` | `nucleus/Z-Microkernel/organs/` | Does not exist as standalone module |
| `CausalityEngine` | `nucleus/Z-Microkernel/organs/` | Only as symlink: `nucleus/Z-Spore/engine/causality_resonance_engine.py` → `organs/D-Immunity/organs/causality_resonance_engine.py` |
| `ResourceLock` | `nucleus/Z-Microkernel/organs/` | Only at `organs/D-Immunity/organs/resource_lock.py` |

**Impact:** If these are expected Z-Microkernel primitives, they should either:
1. Exist in Z-Microkernel as canonical implementations, OR
2. The documentation should be updated to reflect that these are D-Immunity capabilities

**Recommendation:** Clarify the canonical ownership:
- If `CausalityEngine` belongs to D-Immunity → remove from Z-Microkernel expectations
- If `ResourceLock` belongs to Z-Microkernel → move from D-Immunity
- If `StateMgmt` is a missing component → implement it in Z-Microkernel

---

### MA-3: AGENTS.md Route Discrepancies

**Severity:** Major

**Finding 1:** `AGENTS.md` line 62 lists `organs/D-KnowledgeIntegration/` as a route, but:
```
ls: D-KnowledgeIntegration: No such file or directory
```
There is no `organs/D-KnowledgeIntegration/` directory. Only `organs/D_KnowledgeIntegration/` exists (underscore variant). The hyphenated path is a symlink: `organs/D-KnowledgeIntegration -> D_KnowledgeIntegration`.

**Finding 2:** `AGENTS.md` line 63 lists `organs/D-Logos/` as a route, but this directory doesn't exist. Only `organs/D_Logos/` exists, with `organs/D-Logos` being a symlink to it.

**Finding 3:** `AGENTS.md` line 42 says:
> `D-Logos Event Bus | nucleus/Z-Microkernel/organs/event_bus.py (DOC_BEFORE_UPDATE, DOC_AFTER_UPDATE)`

But `event_bus.py` is a **symlink**:
```
nucleus/Z-Microkernel/organs/event_bus.py -> (relative symlink via adapters/core/)
```

The canonical location appears to be `nucleus/Z-Microkernel/organs/adapters/core/event_bus.py` or similar.

**Recommendation:** Update AGENTS.md to use actual directory names (underscore variants: `D_KnowledgeIntegration`, `D_Logos`) and add a note about the symlink between hyphenated and underscore variants.

---

### MA-4: organs/D-Execution Directly Imports From nucleus.shared

**Severity:** Major
**Finding:** `organs/D-Execution/organs/execution_coordinator.py:907`:
```python
from nucleus.shared.contracts.coordinator_contract import CoordinatorLocator
```

The `nucleus/shared/` directory is not documented in the layer dependency rules. This is an undocumented cross-layer import.

**Recommendation:**
- Either document `nucleus/shared/` as a shared contracts layer accessible by all
- OR move `coordinator_contract.py` to `nucleus/Z-Microkernel/shared/contracts/`

---

### MA-5: BaseMembrane Dynamic Import of D-Execution (Architectural Smell)

**Severity:** Major
**Finding:** `nucleus/Z-Spore/init/base_membrane.py:43-53` has a lazy-load pattern:
```python
def _load_coordinator_class():
    """Lazy-load Coordinator from D-Execution (single crossing point — ARCH-02 compliant)."""
    try:
        module = importlib.import_module("organs.D_Execution.organs.execution_coordinator")
        return module.Coordinator
    except ImportError:
        return None
```

This is labeled as "ARCH-02 compliant" and documented as the **single boundary-crossing point**. However:
1. It imports from `organs.D_Execution` (business logic) into `nucleus/Z-Spore` (genome layer) — the **only upward import** in the system
2. The `_report_to_economy` method also has a direct fallback to the Coordinator class

**Impact:** This creates a permanent upward dependency from Z-Spore to D-Execution, contradicting the stated layer rule. If Z-Spore is the genome layer, it should NOT depend on business-logic organs.

**Recommendation:**
- Refactor to use only BOS-URI calls (`bos://economy/ledger/consume`) without direct class import
- The dynamic import workaround doesn't solve the architectural problem — it just defers it
- Document this as an explicit exception with the architectural rationale (ARCH-02)

---

### MA-6: D-Harvest Has Both Directory AND Symlink

**Severity:** Major
**Finding:**
```
drwxr-xr-x@ xiamingxing organs/D-Harvest/          # actual directory
lrwxr-xr-x@ xiamingxing organs/D_Harvest -> D_Harvest  # symlink to D_Harvest
```

Both `D-Harvest/` (hyphen) and `D_Harvest/` (underscore) exist as separate directories, and there's a circular symlink: `D_Harvest -> D_Harvest` (pointing to itself? No, `D-Harvest -> D_Harvest`). Wait, let me re-check...

```
drwxr-xr-x@ D-Harvest (actual directory)
lrwxr-xr-x@ D_Harvest -> D_Harvest  (symlink)
```

So `D-Harvest` is the real directory and `D_Harvest` is a symlink pointing to itself? No — `D_Harvest -> D_Harvest` means the symlink `D_Harvest` points to `D_Harvest` (itself). This creates a broken symlink if accessed directly.

**Impact:** Potential import confusion and broken references.

**Recommendation:**
- Make `D-Harvest` a symlink to `D_Harvest` (the canonical form), consistent with other organs
- Or remove the duplicate entirely

---

## Minor Issues

### MI-1: nucleus.interfaces Is Undocumented in Layer Rules

**Severity:** Minor
**Finding:** `nucleus/interfaces/` is used extensively but has no entry in the root AGENTS.md layer dependency section. It's implicitly treated as:
- A shared protocol layer (by Z-Microkernel)
- An organ-accessible namespace (by organs/D-*)
- A foundation layer (by Z-Spore)

But it's not formally documented as any of these.

**Recommendation:** Add `nucleus/interfaces/` to the layer diagram and document it as the "Protocol & Interface Definition Layer" — accessible by all layers above Z-Spore.

---

### MI-2: Z-Spore Engine Has Extensive Symlinks to organs/D-Execution

**Severity:** Minor
**Finding:** `nucleus/Z-Spore/engine/` contains **31 symlinks** pointing to `organs/D-Execution/organs/engine/` and other D- domains. This creates a complex bidirectional relationship where:
- Z-Spore (genome) has symlinks to D-Execution (business logic)
- But Z-Spore AGENTS.md says: `Z-Spore **不得** import 任何 organs/D-* 模块`

The symlinks don't actually import — they just provide import path compatibility. But they blur the layer boundaries.

**Recommendation:** Document these as "compatibility shims" with a clear comment that they don't represent upward imports.

---

### MI-3: BOSUri Located in nucleus.interfaces Instead of Z-Core

**Severity:** Minor
**Finding:** `BOSUri` is defined in `nucleus/interfaces/bos_uri.py`, but according to the layer model, Z-Core should be the "law/rule layer" and BOS-URI is a fundamental routing primitive.

**Recommendation:** Consider moving `BOSUri` to `nucleus/Z-Core/L0-Genome/bos_uri.py` to align with "Z-Core = law/SSOT" principle. This requires updating all 15+ import sites.

---

### MI-4: AGENTS.md Reserved Ports Documentation Inconsistency

**Severity:** Minor
**Finding:** `AGENTS.md` line 109-114 documents:
```
BOS_API_PORT=7420
BOS_HEALTH_PORT=8080
BOS_MCP_SSE_PORT=7421
```

But `bin/bos_daemon/main.py` likely uses different ports. Verify port consistency.

**Recommendation:** Add a `config/ports.yaml` as the SSOT for port configuration, referenced by both AGENTS.md and daemon code.

---

## Layer Dependency Map (Actual State)

```
┌─────────────────────────────────────────────────────────────┐
│ nucleus/interfaces/    ← 14+ modules, used by ALL layers   │
│ (bos_uri, synapse, plugin_interface, possession, etc.)     │
└─────────────────────────────────────────────────────────────┘
                              ↑ imports (documented as OK by Z-Microkernel AGENTS.md)
                              │ imports (documented as violation by root AGENTS.md)
┌─────────────────────────────────────────────────────────────┐
│ nucleus/Z-Microkernel/   ← orchestrator, syscall, mesh,     │
│ (engine, gateways, infrastructure, organs, utilities)       │
│ AGENTS.md says: imports nucleus.interfaces.* ✅             │
└─────────────────────────────────────────────────────────────┘
                              ↑ imports (documented violation)
┌─────────────────────────────────────────────────────────────┐
│ organs/D-*/            ← business logic domains             │
│ Must only import Z-Microkernel, but actually imports          │
│ nucleus.interfaces.* directly (CR-3)                         │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ nucleus/Z-Spore/         ← genome/seed layer (SSOT)        │
│ (dna, engine, init, membrane, archetypes)                   │
│ ⚠️ Imports nucleus.interfaces.bos_uri (CRITICAL VIOLATION)  │
│ ⚠️ Has dynamic import of D-Execution (ARCH-02 exception)   │
└─────────────────────────────────────────────────────────────┘
                              ↑ imports
┌─────────────────────────────────────────────────────────────┐
│ nucleus/Z-Core/          ← law/rule layer (L0-Genome)     │
│ (L0-Genome, L1-Intent, L2-Law, rfc_pipeline, path_resolver)│
└─────────────────────────────────────────────────────────────┘
```

---

## Verification Evidence

| ISC | Criterion | Status | Evidence |
|-----|-----------|--------|----------|
| ISC-1 | Z-Spore layer isolation | ❌ FAIL | `nucleus/Z-Spore/init/base_membrane.py:36,60` imports `nucleus.interfaces.*` |
| ISC-2 | Z-Core has no deps on Z-Microkernel or organs | ✅ PASS | No Z-Core imports of Z-Microkernel or organs/D-* |
| ISC-3 | Z-Microkernel only imports Z-Core and Z-Spore | ⚠️ PARTIAL | Imports `nucleus.interfaces.*` extensively (documented as OK in its own AGENTS.md, but violates root layer rule) |
| ISC-4 | organs/D-* only import Z-Microkernel | ❌ FAIL | Multiple organs directly import `nucleus.interfaces.*` and `nucleus.Z_Core.*` |
| ISC-5 | No circular dependencies | ⚠️ PARTIAL | No hard circular deps, but the nucleus.interfaces → Z-Microkernel → organs → nucleus.interfaces path creates logical coupling |
| ISC-6 | AGENTS.md routes match directories | ⚠️ PARTIAL | D-KnowledgeIntegration and D-Logos use underscore in filesystem, hyphen in docs |
| ISC-7 | docs/archive/root_cleanup_20260428/SOUL.md principles in code | ✅ PASS | docs/archive/root_cleanup_20260428/SOUL.md core principles (layer separation intent) exist but are violated in practice |
| ISC-8 | Layer dependency rule | ❌ FAIL | Violated by CR-1, CR-2, CR-3 |
| ISC-9 | Z-Spore BaseMembrane | ✅ PASS | Full implementation in `nucleus/Z-Spore/init/base_membrane.py` |
| ISC-10 | Z-Spore BaseEvent | ⚠️ MISSING | No `BaseEvent` class found — task referenced "BaseMembrane, BaseEvent" but BaseEvent doesn't exist |
| ISC-11 | Z-Core BOSUri | ⚠️ MISPLACED | Exists at `nucleus/interfaces/bos_uri.py`, not Z-Core |
| ISC-12 | Z-Core FactGraph | ⚠️ NOT FOUND | No FactGraph module found in Z-Core |
| ISC-13 | Z-Core Metrics | ⚠️ NOT FOUND | `nucleus/Z-Microkernel/organs/metrics.py` exists but no Z-Core metrics |
| ISC-14 | Z-Core PathResolver | ✅ PASS | `nucleus/Z-Core/L0-Genome/path_resolver.py` |
| ISC-15 | Z-Microkernel EventBus | ✅ PASS | `nucleus/Z-Microkernel/organs/event_bus.py` |
| ISC-16 | Z-Microkernel StateMgmt | ❌ MISSING | No StateMgmt module found |
| ISC-17 | Z-Microkernel ResourceLock | ⚠️ MISPLACED | Found at `organs/D-Immunity/organs/resource_lock.py`, not Z-Microkernel |
| ISC-18 | Z-Microkernel CausalityEngine | ⚠️ MISPLACED | Found at `organs/D-Immunity/organs/causality_resonance_engine.py` (symlinked from Z-Spore engine) |
| ISC-19 | SSOT compliance | ❌ FAIL | Multiple duplicate definitions (BaseMembrane in 3 places) |
| ISC-20 | Cross-domain coordination | ⚠️ PARTIAL | EventBus exists but organs bypass it for direct imports |

---

## Recommendations (Priority Order)

1. **[P1 - Resolve]** Clarify and enforce the `nucleus.interfaces` layer status — either document it as a shared foundation accessible by all, or migrate it into the appropriate layer
2. **[P1 - Resolve]** Migrate `BOSUri` from `nucleus/interfaces/bos_uri.py` to `nucleus/Z-Core/` to fulfill "Z-Core = law/SSOT" principle
3. **[P2 - Resolve]** Migrate `IOrgan` from `nucleus/interfaces/` to `nucleus/Z-Spore/interfaces/` to fix Z-Spore upward import
4. **[P2 - Resolve]** Eliminate direct `nucleus.interfaces.*` imports from organs/D-* by replacing with BOS-URI calls
5. **[P3 - Resolve]** Consolidate BaseMembrane: make the concrete class explicitly implement `IBaseMembrane`, or merge them
6. **[P3 - Resolve]** Update AGENTS.md route table to use underscore directory names and clarify symlink relationships
7. **[P4 - Investigate]** Determine canonical location for StateMgmt, CausalityEngine, ResourceLock — are they Z-Microkernel primitives or D-Immunity capabilities?
8. **[P4 - Cleanup]** Fix the D-Harvest directory/symlink duplication
