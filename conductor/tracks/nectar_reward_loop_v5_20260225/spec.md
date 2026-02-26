---
Type: Document
Status: ACTIVE
Version: 1.1
Owner: '@System'
Created: 2026-02-26
Updated: 2026-02-26
Layer: L2
---

# Specification - RFC-015: Nectar Reward Loop & Economic Metabolism (V5.2 Revised)

## Overview
RFC-015 activates the automated economic metabolism of SharedBrain. It establishes a closed-loop reward system where Agents earn EU based on task utility, while enforcing inflation control, gene royalties, and security-aware scoring. This revision aligns the economy with the V5 EventBus and L0 Auditor architecture.

## Functional Requirements
- **Event-Driven Economic Flow**:
    - All economic actions (Mint, Stake, Slash, Refund) must publish a `HiveEvent` to the EventBus.
    - Implement an `EconomySubscriber` to handle complex logic like dividend distribution asynchronously.
- **Dynamic Reward & Inflation Control**:
    - Implement an `InflationStabilizer` that calculates a coefficient ($I_c$) based on total supply and velocity.
    - Reward Formula: $R = Utility \times BaseMultiplier \times (1 / I_c)$.
- **Gene-Royalty Dividends**:
    - When a Pro-GENE fragment is assembled and executed, the system must identify the `author` (via `genes` table).
    - A fixed percentage (e.g., 5%) of the task reward is minted and sent to the GENE author as a "Legacy Dividend".
- **Security-Aware Scoring**:
    - Integrate the `UtilityScoringEngine` with the `L0Auditor`.
    - If a task execution triggered a `SEC_WARNING` or `AUDIT_FAIL` event, the utility score is automatically slashed by 50-100%.
- **Dreaming Mode (Hibernation)**:
    - Agents with balance < 5.0 EU enter "Dreaming Mode".
    - In this mode, proactivity tokens are restricted, but the Agent performs `Autonomous Maintenance` tasks to earn small welfare grants.

## Non-Functional Requirements
- **Consistency**: Use `HiveMemory` transaction locks (SEC-004) for all balance updates.
- **Auditability**: Every economic event must include a `trace_id` linking back to the original task intent.
- **Zero-Footprint**: Logic must remain 100% offline and use standard libraries.

## Acceptance Criteria
- [ ] System automatically calculates and applies a dividend to a GENE author upon task completion.
- [ ] A security violation during a task results in a documented reward reduction in `economy_logs`.
- [ ] The total EU supply is visible via `./brain v5_status` and reflects inflation adjustments.
- [ ] EventBus logs show `intent: "grant_eu"` and `intent: "dividend_paid"` events.

## Out of Scope
- Decentralized cross-node consensus (addressed in ZK-PoA v3).
- Real-time trading of GENE rights between Agents.
