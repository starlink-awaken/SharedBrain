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

- [ ] **ILS Core Realization**: Implement actual logic for `_trace_axioms`, `_audit_rti`, `_check_reversibility`, `_check_layer_alignment`, and `_check_precedent` in `ils-core.py`.
    - [ ] S0: Implement God Mode & Emergency Mode bypass.
    - [ ] S1: Implement RFC/Task ID trace validation.
    - [ ] S2: Implement Rule-R/T/I real-time audit.
    - [ ] S3: Implement Reversibility check (Trash-can logic).
    - [ ] S4: Implement Layer Alignment with LRU Caching.
    - [ ] S5: Implement Precedent matching.
    - [ ] Integration: Verify with ProxyTrap.
- [x] **Governor Enforcement**: Ensure `InSituGovernor` correctly intercepts all L4 actions via `validate_action`. (ProxyTrap hook active, but needs real logic from ILS)
- [ ] **3PC Sync Performance**: Optimize SQLite/Git/Vector commit latency in `EventLogManager`.
- [ ] **Evaluator Completion**: Implement missing checks in `evaluator.py`:
    - [ ] Derivation check
    - [ ] Loop detection
    - [ ] Protocol-T Coverage check
    - [ ] Exemption check

## ⚠️ P1: High Priority (Epoch Beta Blocker)

- [ ] **Matrix Visualization**: Fix coherence graph rendering in Dashboard (currently broken).
- [ ] **Worker Allocator**: Implement real resource allocation logic in `post-change-trigger.py`.
- [ ] **SkillForge Generator**: Implement actual LLM call logic in `skillforge/generator.py`.
- [ ] **TODO Noise Cleanup**: Fix `todo-scanner.py` to reduce 99.8% false positive rate.

## 📝 P2: Medium Priority (Optimization)

- [ ] **Vector Indexing**: Implement incremental indexing for new memories.
- [ ] **Doc Integrity**: Fix broken links in `GOVERNANCE_INDEX.md` and `Context/README.md`.

## 📉 P3: Low Priority (Backlog)

- [ ] **CLI Polish**: Add color output to `./brain status`.
- [ ] **Doc Archive**: Move deprecated RFCs to archive.
