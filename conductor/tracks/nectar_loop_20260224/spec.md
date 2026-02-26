---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Specification - RFC-010: Nectar Reward Loop

## Overview
Implementation of the feedback-to-resource loop for the SharedBrain EU economy. This track completes the economic metabolic cycle by allowing Agents to earn EU through successful task delivery, while ensuring system survival via welfare mechanisms.

## Functional Requirements
- **Utility Scoring Engine (Hybrid)**:
    - Integration with `MEMRL` to process user feedback (Accept/Reject).
    - Capture of automated performance metrics (Execution time, Test pass rate).
    - Formula: `Utility = (Feedback_Weight * User_Signal) + (Metric_Weight * Performance_Signal)`.
- **Dynamic Reward Mechanism (Minting)**:
    - Calculation of rewards based on current `utility_score`.
    - Dynamic adjustment factor based on "Hive Scarcity" (e.g., higher rewards when system entropy is low).
- **Comprehensive Welfare System**:
    - **Auto-Refill**: Triggers when balance reaches zero, resetting to a minimal "Life Support" baseline (10.0 EU).
    - **Daily Allowance**: Pulsar-driven daily grant of 2.0 EU per active Agent.
    - **Hive Credit**: Implementation of a debt ledger allowing Agents to borrow against future utility.
- **Full Transactional Ledger**:
    - Extension of `economy_logs` to support a double-entry style ledger.
    - Recording of `STAKE`, `REFUND`, `MINT_BONUS`, `WELFARE_GRANT`, and `CREDIT_ISSUED` events.

## Non-Functional Requirements
- **Atomic Consistency**: Economic rewards must be atomic with the task completion event in the `EventBus`.
- **Transparency**: Every economic event must be visible via the V5 Dashboard.

## Acceptance Criteria
- [ ] Agent balance increases correctly after a "High Utility" task completion.
- [ ] Welfare Auto-Refill triggers correctly when balance hits zero.
- [ ] Every transaction is searchable in the full ledger with its associated `TraceID`.
