# Implementation Plan - RFC-010: Nectar Reward Loop

This plan outlines the steps to implement the economic metabolic cycle.

## Phase 1: Reward & Utility Logic
- [ ] Task: Implement the `UtilityScoringEngine` in `08-infrastructure/02-systems/governance/economy.py`.
- [ ] Task: Write unit tests for the hybrid utility calculation formula.
- [ ] Task: Extend `NectarLedger` with `mint_reward()` and `process_refund()` methods.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Logic' (Protocol in workflow.md)

## Phase 2: Transactional Ledger
- [ ] Task: Update the `economy_logs` table schema to support detailed transaction types.
- [ ] Task: Implement the `FullLedger` recorder to log every energy flow.
- [ ] Task: Integrate ledger recording into the existing `stake()` method.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Ledger Integrity' (Protocol in workflow.md)

## Phase 3: Welfare & Pulsar Hooks
- [ ] Task: Implement the `WelfareManager` with Auto-Refill and Hive Credit logic.
- [ ] Task: Add a Pulsar hook to process the Daily Allowance grant.
- [ ] Task: Create a stress-test script simulating an Agent running out of EU and recovering via Welfare.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Metabolic Survival' (Protocol in workflow.md)

## Phase 4: Full Loop Integration
- [ ] Task: Update `sharedbrain-interface.py` to trigger the reward loop upon task completion.
- [ ] Task: Enhance the V5 Dashboard to show the "Hive Credit" and "Daily Allowance" history.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Complete Cycle' (Protocol in workflow.md)
