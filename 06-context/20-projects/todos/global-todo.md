---
Type: Task
Status: ACTIVE
Version: 1.5
Owner: '@Prime'
Created: 2026-02-19
Updated: 2026-02-26
Layer: L3
Authority: 06-context/INDEX.md
---

# GLOBAL_TODO

System-wide critical task tracking for Epoch Beta v5.1 (The Hive Sovereignty).

**SSOT**: This file is the Single Source of Truth for P0/P1 tasks.
**Archive**: Completed tasks are moved to `history/archive-20260225.md`.

## 🚀 P1: High Priority (Active Implementation)

- [x] **Task 1: Sovereign Guardrail Closure (v5.2 blocker)**: Ship Ethics-Override (interactive CLI), Physic-Guard (ILS path leak prevention), and AST/Compile preflight gate in `brain.ts`. ✅
- [ ] **GENE Pack Persistence**: Move `CapabilityPack` hardcoded registry in `gene_master.py` to a new `capability_packs` SQLite table.
- [ ] **Distributed SkillForge**: Connect `MEMRL` to `Sovereign Relay` for cross-node experience distillation.
- [ ] **Gene Library Expansion**: Distill and archive at least 10 high-utility Genes from diverse sessions. (Current: 3/10)

---
## 📝 P2: Medium Priority (Optimization & Expansion)

### From .sisyphus Plans (Status Updates)

#### Sprint 0 Calibration - Partial Complete ⚠️
- [ ] Complete `test_sprint0_calibration.py` test suite with all scenarios defined in plan.
- [ ] Implement timeout tests (48h/72h) using `freezegun`.
- [ ] Verify SOFT_MODE audit logging across all test scenarios.
- **Reference**: `.sisyphus/plans/sprint-0-calibration-execution.md`

#### V5 Post-MVP Hardening - Review Needed ⚠️
- [ ] Review `HiveMemory` implementation for completeness and correctness.
- [ ] Verify ZK-PoA Handshake (real cryptography) implementation in `zk_poa.py`.
- [ ] Review ResidualExtractor LLM pipeline integration.
- [ ] Update plan status once review is complete.
- **Reference**: `.sisyphus/plans/v5-post-mvp-hardening.md`

#### Agentic Workflow Phase 1 - Review Needed ⚠️
- [ ] Verify `ReActLoop` controller implementation exists and follows RFC skeleton.
- [ ] Review unit tests for state transitions, timeout, and error handling.
- [ ] Confirm LLM stub integration points are documented for future Hybrid Cortex wiring.
- [ ] Update plan status once review is complete.
- **Reference**: `.sisyphus/plans/agentic-workflow-phase1.md`

#### LLM Integration - Partial Complete ⚠️
- [ ] Complete `ModelRouter` integration into `/api/chat` FastAPI backend.
- [ ] Verify SSE streaming works end-to-end with Chat UI.
- [ ] Update all model adapters (Anthropic, OpenAI, Ollama) to use streaming consistently.
- [ ] Update plan status once integration is verified.
- **Reference**: `.sisyphus/plans/llm-integration.md`

---
## 📝 P2: Medium Priority (Optimization & Expansion)

- [ ] **Visual Coherence UI (Phase 2)**: Deepen React/Three.js frontend for Gravitational Coherence Graph. Integrate EU flow and DNA residuals.
- [ ] **Persistent GEP Fingerprinting**: Upgrade `FileSystemGuardian` to use "product fingerprints" instead of simple name matching.
- [ ] **Mockable Sovereignty Layer**: Implement a simulation/mocking interface for `ConnectivityMonitor`.

---
## 🔬 P3: Research & Future (Reserve)

- [ ] **Research: Phase 3 Sovereign Evolution**: Investigate CRDT-based state reconciliation for multi-terminal sync.
- [ ] **Track 12 (Future)**: Research **Wasm Runtime Isolation (Tier C)**.
- [ ] **Track 14 (Sync)**: **Sovereignty Synchronization (RFC-013)**. Investigate CRDT-based state reconciliation for multi-terminal hive sync.
- [ ] **EvoMap (GEP) Integration**: Build `EvoMapConnector` for capability sharing/assimilation when external ecosystem matures.

- [ ] **Task 1: Sovereign Guardrail Closure (v5.2 blocker)**: Ship Ethics-Override (interactive CLI), Physic-Guard (ILS path leak prevention), and AST/Compile preflight gate in `brain.ts`.
- [ ] **RFC-014 Refinement**: Implement interactive CLI `Ethics-Override` prompt (currently placeholder).
- [ ] **GENE Pack Persistence**: Move `CapabilityPack` hardcoded registry in `gene_master.py` to a new `capability_packs` SQLite table.
- [ ] **System-wide Audit Hardening**: Implement `Physic-Guard` in ILS to prevent path leaks. Add mandatory AST/Compile check in `brain.ts` for pre-flight safety.
- [ ] **Distributed SkillForge**: Connect `MEMRL` to `Sovereign Relay` for cross-node experience distillation.
- [ ] **Gene Library Expansion**: Distill and archive at least 10 high-utility Genes from diverse sessions. (Current: 3/10)

## 📝 P2: Medium Priority (Optimization & Expansion)

- [ ] **Visual Coherence UI (Phase 2)**: Deepen React/Three.js frontend for the Gravitational Coherence Graph. Integrate EU flow and DNA residuals.
- [ ] **Persistent GEP Fingerprinting**: Upgrade `FileSystemGuardian` to use "product fingerprints" instead of simple name matching.
- [ ] **Mockable Sovereignty Layer**: Implement a simulation/mocking interface for `ConnectivityMonitor`.

## 🔬 P3: Research & Future (Reserve)

- [ ] **Research: Phase 3 Sovereign Evolution**: Investigate CRDT-based state reconciliation for multi-terminal sync.
- [ ] **Track 12 (Future)**: Research **Wasm Runtime Isolation (Tier C)**.
- [ ] **Track 14 (Sync)**: **Sovereignty Synchronization (RFC-013)**. Investigate CRDT-based state reconciliation for multi-terminal hive sync.
- [ ] **EvoMap (GEP) Integration**: Build `EvoMapConnector` for capability sharing/assimilation when external ecosystem matures.
