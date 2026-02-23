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
**Strategic Reference**: [Project Symbiosis: Epoch Beta Blueprint](../../../03-vision/02-strategy/epoch-beta-blueprint.md)

## 🚨 P0: Critical (Immediate Action)

- [x] **ILS Core Realization**: Implement actual logic for `_trace_axioms`, `_audit_rti`, `_check_reversibility`, `_check_layer_alignment`, and `_check_precedent` in `ils_core.py`.
- [x] **Governor Enforcement**: Ensure `InSituGovernor` correctly intercepts all L4 actions.
- [x] **Dynamic Squad Verification**: Verify Dynamic Squad formation for high-priority tasks.

## ⚠️ P1: High Priority (Epoch Beta Blocker)

- [x] **Self-Heal Protocol**: Implement automated system-wide self-healing.
- [x] **CCI Engine Realization**: Dynamic score calculation based on event_log.db success rates.

## 📝 P2: Medium Priority (Optimization)

- [x] **Dashboard Integration**: Complete the holistic dashboard frontend.
- [ ] **Feature Registry Maintenance**: Continuously update `06-context/30-areas/capabilities/SYSTEM_FEATURES.md` whenever new features, CLI commands, or subsystems are added to the project.
- [ ] **Python Runtime Isolation**: Apply the RFC-023 architecture to Python `.venv` and `__pycache__`, relocating them to `.runtime/python/` with symlinks.
- [ ] **Runtime Guardian Bot**: Enhance `gardener.py` or create an Antibody bot to auto-scan and evict newly created `node_modules` inside cognitive pillars.
- [ ] **Zero-Install Evaluator**: Evaluate migrating CLI operational scripts to Deno/Bun standalone binaries to achieve zero local dependency footprint.

## 🛤️ Evolution Tracks (Epoch Beta Roadmap)

### Track 1: Cognitive Memory (Synapse & xMemory)
- [x] **RFC-019**: Matrix-Graph Architecture Realization (Episode-Semantic-Theme model).
- [x] Implement SQLite-based Graph DB schema and Spreading Activation logic.
- [x] Deploy `graph_cli.py` for manual causality mapping.
- [ ] Integrate **qmd/mnemon** style local graph storage for 90% token reduction in recall.

### Track 2: Precision Interaction (Code-Mode & Cache)
- [x] **RFC-020**: SharedBrain Bridge v2 (LSP, GBNF & Caching).
- [x] Implement **Code Mode SDK** (`code_mode_sdk.py`).
- [x] Implement **Cache-Aware Prompting** assembler (`prompt_assembler.py`).
- [ ] Integrate Logit Masking (GBNF) for 100% JSON reliability.
- [ ] Expose symbol-level precision API in `./brain`.

### Track 3: Recursive Evolution (SkillForge & GEP)
- [x] **RFC-021**: SkillForge Implementation (Autonomous trajectory distillation).
- [x] Implement **SkillForge Distiller** prototype (`skillforge_distiller.py`).
- [ ] Implement Reward Assignment Engine based on **MEMRL** (Intent-Experience-Utility triplets).
- [ ] Distill high-Q trajectories into biological `Gene` cards (GEP protocol compatible).

### Track 4: Sovereign Connection (Relay & PARA)
- [x] **RFC-022**: Sovereign Bridge (WebSocket Relay & Low-Entropy Structure).
- [x] **PARA Refactor**: Re-align `06-context` sub-directories to PARA states (InProgress/Ready/Archive).
- [x] Global Reference update (`update_refs.py`) to align all system paths.
- [x] Implement **Sovereign Relay** client (`ws_client.py`).
- [ ] Deploy external-internal relay for remote Cortex Commands.
- [ ] Add Local-First (Offline) execution profiles.

## 🏗️ Epoch Beta Phase 2: Hardening & Determinism
- [x] **Security Sandbox**: Implemented `SecureSandbox` with AST validation and `CodeModeSDK` with L4 Governor integration.
- [x] **GBNF Determinism**: Created GBNF grammar prototype (`tool_response.gbnf`).
- [x] **Lateral Inhibition**: Implemented `max_nodes` capping in Matrix Graph.
- [x] **Automated Pruning**: Deployed `gardener.py` for stale node cleanup.

## 📉 P3: Low Priority (Backlog)

- [x] **CLI Polish**: Add color output to `./brain status`.
