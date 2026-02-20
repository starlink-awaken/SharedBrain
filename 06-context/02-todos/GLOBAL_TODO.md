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

- [x] **ILS Core Wrappers**: Complete integration of `InSituGovernor`, `SystemHealthManager`, `EventLogManager` in `04-governance/02-standards/ils-core.py`. (Phase 1 Complete)
- [x] **Governor Enforcement**: Ensure `InSituGovernor` correctly intercepts all L4 actions via `validate_action`. (Verified via ProxyTrap)
- [x] **3PC Sync Integrity**: Verify atomic commit across SQLite/Git/Vector in `EventLogManager`. (Async Batch Implemented)
- [x] **Evaluator Implementation**: Implement missing checks in `evaluator.py`:
    - [x] Derivation check
    - [x] Loop detection
    - [x] Coverage check
    - [x] Exemption check

## ⚠️ P1: High Priority (Epoch Beta Blocker)

- [x] **Worker Allocator**: Complete `post-change-trigger.py` resource allocation logic. (Heartbeat & CCI Integrated)
- [x] **SkillForge Generator**: Implement LLM call logic in `skillforge/generator.py`. (Hybrid Router Active)
- [ ] **Matrix Visualization**: Fix coherence graph rendering in Dashboard.

## 📝 P2: Medium Priority (Optimization)

- [x] **3PC Performance**: Optimize SQLite write latency. (Threaded Batching Active)
- [ ] **Vector Indexing**: Implement incremental indexing for new memories.

## 📉 P3: Low Priority (Backlog)

- [ ] **CLI Polish**: Add color output to `./brain status`.
- [ ] **Doc Cleanup**: Archive deprecated RFCs.
