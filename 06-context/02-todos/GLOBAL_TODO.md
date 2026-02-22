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
- [x] **Governor Enforcement**: Ensure `InSituGovernor` correctly intercepts all L4 actions.
- [x] **Dynamic Squad Verification**: Verify Dynamic Squad formation for high-priority tasks.

## ⚠️ P1: High Priority (Epoch Beta Blocker)

- [x] **Self-Heal Protocol**: Implement automated system-wide self-healing.
- [x] **CCI Engine Realization**: Dynamic score calculation based on event_log.db success rates.

## 📝 P2: Medium Priority (Optimization)

- [x] **Dashboard Integration**: Complete the holistic dashboard frontend.
- [ ] **Feature Registry Maintenance**: Continuously update `06-context/05-capability-map/SYSTEM_FEATURES.md` whenever new features, CLI commands, or subsystems are added to the project.

## 📉 P3: Low Priority (Backlog)

- [x] **CLI Polish**: Add color output to `./brain status`.
