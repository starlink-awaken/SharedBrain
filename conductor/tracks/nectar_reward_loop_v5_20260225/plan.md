# Implementation Plan - RFC-015: Nectar Reward Loop & Utility Engine

This plan outlines the implementation of the automated economic metabolism, focusing on reward loops, royalties, and stability.

## Phase 1: Multi-Trigger Minting & Scoring
- [ ] **Task: Enhance `UtilityScoringEngine` for Incremental Logic**
    - [ ] Update `calculate_utility()` to handle partial task progress signals.
    - [ ] Implement the "Safety-Penalty" multiplier (50% reduction on security warnings).
- [ ] **Task: Hook Minting into Interface Hooks**
    - [ ] Update `sharedbrain-interface.py` to trigger `mint_reward()` on intermediate `accept` signals.
    - [ ] Write TDD tests for incremental reward accumulation.
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: Scoring' (Protocol in workflow.md)**

## Phase 2: Dynamic Inflation & Recirculation
- [ ] **Task: Implement Inflation Coefficient ($I_c$) Calculator**
    - [ ] Create a `MonitorEngine` to track `Total Supply` and `Velocity of Money` in `HiveMemory`.
    - [ ] Implement the scaling logic for the reward multiplier.
- [ ] **Task: Implement Storage & API Taxes**
    - [ ] Add `calculate_resource_tax()` in `economy.py`.
    - [ ] Integrate tax deduction into the `Pulsar` heartbeat loop.
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: Recirculation' (Protocol in workflow.md)**

## Phase 3: Gene-Royalty & Attribution
- [ ] **Task: Track GENE Fragment Usage**
    - [ ] Update `GeneMaster.py` to log which GENE fragments were used in each `TraceID`.
- [ ] **Task: Implement Royalty Dividend Distribution**
    - [ ] Create `distribute_royalty()` method with `Dynamic-Decay` logic.
    - [ ] Verify that creators' balances are updated when their GENEs are utilized.
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: Royalties' (Protocol in workflow.md)**

## Phase 4: Hibernation & High-Frequency Caching
- [ ] **Task: Implement "Dreaming Mode" (Hibernation)**
    - [ ] Add `status` column to `agents` table (ACTIVE/HIBERNATING).
    - [ ] Implement low-power maintenance logic in `evolution-engine.py`.
- [ ] **Task: Implement Memory-Sync-Ledger**
    - [ ] Create a thread-safe memory buffer for high-frequency EU transactions.
    - [ ] Implement asynchronous batch-writing to `hive_memory.db`.
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: Survival' (Protocol in workflow.md)**

## Phase 5: Full Cycle Validation
- [ ] **Task: Economic Loop Simulation**
    - [ ] Run a 100-task simulation with diverse Agent performance levels.
    - [ ] Verify EU total supply remains within healthy bounds under $I_c$ control.
- [ ] **Task: Audit Traceability Verification**
    - [ ] Ensure every energy flow event has a valid `TraceID` and is logged in `economy_logs`.
- [ ] **Task: Conductor - User Manual Verification 'Phase 5: Final Closure' (Protocol in workflow.md)**
