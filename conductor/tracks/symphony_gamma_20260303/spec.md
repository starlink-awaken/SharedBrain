# Track Specification: Symphony Gamma - Distributed Collaboration & Conflict Arbitration

## Overview
This track implements the "Social Layer" of the B-OS metabolism. It enables multiple Agents to safely collaborate on complex `IntentParticle` clusters by introducing concurrency control (Semantic Locks), a decentralized arbitration mechanism, and flexible energy redistribution strategies.

## Functional Requirements

### 1. Semantic Locking (BOS-URI Lock)
- **Pessimistic Enforcement**: Implement a `ResourceLock` registry in the microkernel. Agents must acquire a lock on a `bos://` URI before performing any `write` or `refactor` action.
- **Lease Management**: Locks are lease-based (e.g., 5-minute timeout) to prevent "zombie locks" if an Agent crashes.

### 2. Conflict Arbitration (The Arbitrator)
- **Dispute Detection**: Automatically trigger arbitration when multiple Agents request overlapping locks or submit conflicting sub-task completions.
- **Resolution Engine**:
    - **Tier 1 (Automated)**: Higher `RoleProfile.access_level` wins.
    - **Tier 2 (Sovereign)**: If levels are equal or the target is a `nucleus/` node, suspend and request decision from @Prime.

### 3. Metabolic Energy Redistribution
- **Allocation Strategies**:
    - `FIXED`: Parent particle defines specific EU amounts for each child.
    - `BIDDING`: Sub-particles report their own complexity; parent adjusts shares.
    - `POOLING`: A shared budget available to all particles in a root DAG.
- **Economic Logging**: Every redistribution event must be recorded in the `EnergyLedger`.

### 4. Distributed Coordination Hook
- Update `ArterialOrchestrator` to support parallel particle execution where DAG dependencies allow.

## Non-Functional Requirements
- **Atomicity**: Lock acquisition and release must be atomic (SQLite `BEGIN IMMEDIATE`).
- **Deadlock Prevention**: Integrate with the existing `MetabolicLock` to ensure lock-order consistency.
- **Latency**: Arbitration logic should add <100ms overhead to the task lifecycle.

## Acceptance Criteria
- [ ] Two Agents attempting to modify the same organ simultaneously are correctly sequenced by the `ResourceLock`.
- [ ] A conflict between a Developer role and an Architect role is automatically resolved in favor of the Architect.
- [ ] A root intent correctly distributes its EU budget across three sub-particles using the `POOLING` strategy.
- [ ] Failed sub-tasks correctly trigger an "Arbitration Event" logged in the ledger.

## Out of Scope
- Real-time chat between Agents during arbitration (logic-based negotiation only).
- Distributed locking across multiple physical machines (local OS focus).
