# Specification - RFC-032: Global Coherence Alignment & Evolution Loop Solidification

## Overview
This track implements the "Global Coherence Alignment" (RFC-032) to resolve dimension deviations detected against the L-3 ARCHE Ω.3.0 baseline. It also formalizes the comprehensive evolution methodology (Deduction -> Deviation -> Proposal -> Fix -> Verify -> Eval -> Summary -> Refine -> Evolve) as a permanent, autopoietic system capability.

## Functional Requirements
- **RFC-032 Phase A: Reality Repair & Identity Hardening**
    - **Immune Schema Fix**: Re-initialize `l0_audit.db` with correct `violations` and `ledger` tables.
    - **Identity Enforcement**: Harder ZK-PoA verification in `brain.ts` to eliminate `Unknown-Carrier` entries.
- **RFC-032 Phase B: Physical Substrate Integration**
    - **Unified Hive Core**: Consolidate `audit`, `memory`, `event_log`, and `embeddings` into a single `HIVE_CORE.db` (or a unified access layer with logical namespacing).
    - **Legacy Migration**: Automated script to move existing data into the new unified substrate.
- **RFC-032 Phase C: Vision & Autonomy Upgrade**
    - **Assimilation Axiom**: Update `SOUL.md` and `vision-manifesto.md` to define tasks as "Intent Assimilation" (feeding).
    - **Auto-Evolution Daemon**: Mount the `back-propagation-assistant` as a `PulseSubscriber` to trigger every N cycles.
- **Process Solidification (The 9-Step Loop)**
    - **EVO-SOP Establishment**: Create `04-governance/04-sops/evolution-loop-standard.md`.
    - **CLI Automation**: Implement `./brain evolve` command to guide an Agent through the full 9-step cycle.
    - **L-3 Anchoring**: Inject the "Evolutionary Reflex" into `00-origin/00-arche/LOGOS.yaml`.

## Non-Functional Requirements
- **Zero Data Loss**: Migration must preserve all existing audit trails and memory embeddings.
- **Performance Integrity**: Consolidated database access must maintain < 0.1ms query latency.
- **Philosophical Purity**: All abstractions must strictly align with the 7-plane existence model.

## Acceptance Criteria
- [ ] `./brain dashboard` shows Coherence Score = 1.0 (after calibration).
- [ ] No `Unknown-Carrier` entries in new activity logs.
- [ ] `HIVE_CORE.db` contains all system data with zero "Reality Tears" (Schema errors).
- [ ] `./brain evolve` successfully executes a mock "Self-Correction" cycle.
- [ ] `LOGOS.yaml` updated with Evolutionary Reflex.

## Out of Scope
- Implementing cross-host synchronization (RFC-031).
- Modifying L-2 Nomos standards unrelated to the evolution loop.
