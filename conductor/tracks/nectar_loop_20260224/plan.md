---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Implementation Plan - RFC-010: Nectar Reward Loop

This plan outlines the steps to implement the economic metabolic cycle.

## Phase 1: Reward & Utility Logic
- [x] Task: Implement the `UtilityScoringEngine` in `08-infrastructure/02-systems/governance/economy.py`.
- [x] Task: Write unit tests for the hybrid utility calculation formula.
- [x] Task: Extend `NectarLedger` with `mint_reward()` and `process_refund()` methods.
- [x] Task: Conductor - User Manual Verification 'Phase 1: Logic' (Protocol in workflow.md)

## Phase 2: Transactional Ledger
- [x] Task: Update the `economy_logs` table schema to support detailed transaction types.
- [x] Task: Implement the `FullLedger` recorder to log every energy flow.
- [x] Task: Integrate ledger recording into the existing `stake()` method.
- [x] Task: Conductor - User Manual Verification 'Phase 2: Ledger Integrity' (Protocol in workflow.md)

## Phase 3: Welfare & Pulsar Hooks
- [x] Task: Implement the `WelfareManager` with Auto-Refill and Hive Credit logic.
- [x] Task: Add a Pulsar hook to process the Daily Allowance grant.
- [x] Task: Create a stress-test script simulating an Agent running out of EU and recovering via Welfare.
- [x] Task: Conductor - User Manual Verification 'Phase 3: Metabolic Survival' (Protocol in workflow.md)

## Phase 4: Full Loop Integration
- [x] Task: Update `sharedbrain-interface.py` to trigger the reward loop upon task completion.
- [x] Task: Enhance the V5 Dashboard to show the "Hive Credit" and "Daily Allowance" history.
- [x] Task: Conductor - User Manual Verification 'Phase 4: Complete Cycle' (Protocol in workflow.md)
