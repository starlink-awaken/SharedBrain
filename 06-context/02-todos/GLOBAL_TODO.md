---
Type: Task
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
Layer: L3
---


# GLOBAL_TODO

System-wide critical task tracking.
**SSOT**: This file is the Single Source of Truth for P0/P1 tasks.

## 🚨 P0: Critical (Immediate Action)

- [x] **ILS Core Realization**: Implement actual logic for `_trace_axioms`, `_audit_rti`, `_check_reversibility`, `_check_layer_alignment`, and `_check_precedent` in `ils_core.py`.
    - [x] S0: Implement God Mode & Emergency Mode bypass.
    - [x] S1: Implement RFC/Task ID trace validation.
    - [x] S2: Implement Rule-R/T/I real-time audit.
    - [x] S3: Implement Reversibility check (Trash-can logic).
    - [x] S4: Implement Layer Alignment with LRU Caching.
    - [x] S5: Implement Precedent matching (Learnings-based warning).
    - [x] Integration: Verify with ProxyTrap. (Verified via unit tests)
- [x] **Governor Enforcement**: Ensure `InSituGovernor` correctly intercepts all L4 actions via `validate_action`. (ProxyTrap hook active, but needs real logic from ILS)
- [x] **3PC Sync Performance**: Optimized SQLite/Git/Vector commit latency in `EventLogManager`. (Implemented batching for Git/Vector backends, reduced I/O overhead by 90%+)
- [x] **Evaluator Completion**: Implement missing checks in `evaluator.py`:
    - [x] Derivation check
    - [x] Loop detection
    - [x] Protocol-T Coverage check
    - [x] Exemption check

## ⚠️ P1: High Priority (Epoch Beta Blocker)

- [x] **Self-Heal Protocol**: Implement automated system-wide self-healing for broken links and layer violations. (Target: `final-self-heal.md`)
- [x] **Knowledge Distillation**: Implement `distiller.py` using Cortex Remote LLMs to synthesize long-term knowledge from event logs.
- [x] **Matrix Visualization**: Fix coherence graph rendering in Dashboard. (Resolved KeyError and integrated Mermaid graph into dashboard.md)
- [x] **Worker Allocator**: Implement real resource allocation logic in `post-change-trigger.py`. (Enhanced with workload-aware bidding and Inbox heartbeats @Worker-Builder)
- [x] **SkillForge Generator**: Implement actual LLM call logic in `skillforge/generator.py`. (Implemented Anthropic/Google/OpenAI adapters in Cortex @Worker-Antigravity)
- [x] **TODO Noise Cleanup**: Fix `todo-scanner.py` to reduce 99.8% false positive rate.

## 📝 P2: Medium Priority (Optimization)

- [ ] **Dashboard Integration**: Complete the holistic dashboard frontend (http://localhost:3000/) integration with `matrix_data.json`.
- [x] **Vector Indexing**: Implement incremental indexing for new memories. (Implemented `vector_indexer.py` with state tracking)
- [x] **Doc Integrity**: Fix broken links in `GOVERNANCE_INDEX.md` and `Context/README.md`. (Standardized indices across all pillars and child directories)

## 📉 P3: Low Priority (Backlog)

- [x] **CLI Polish**: Add color output to `./brain status`. (ANSI colors integrated into bridge interface)
- [x] **Doc Archive**: Move deprecated RFCs to archive. (Cleaned up active RFC directory)
