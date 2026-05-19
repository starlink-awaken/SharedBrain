---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Full System Verification & Value Showcase (TRK-037-SHOW)

## Overview
Address the user's "Crisis of Faith" by providing empirical evidence that SharedBrain B-OS is functional, valuable, and stable. This track will build a comprehensive demonstration suite that showcases the system's core "Metabolic Evolution" and "Swarm Intelligence" capabilities.

## Functional Requirements
- **Verification Scenarios**:
    - **Scenario A: The Evolution Loop**: Prove that the system can sense a gap, write its own fix (Python), audit it, and reload it without a restart.
    - **Scenario B: Swarm Synergy**: Simulate two nodes (Node A and Node B) where Node A discovers a solution and Node B "inherits" it via P2P gossip and pays Nectar.
    - **Scenario C: TUI Command Center**: Demonstrate real-time control, EU tax adjustment, and "Neuro-Viz" task queue management.
- **Value Definition**:
    - **Problem Solved**: High-latency human intervention, brittle automation, and knowledge silos.
    - **Value Produced**: Zero-downtime self-healing, collective swarm intelligence, and economic accountability for AI agents.
- **Reproduction Script**:
    - Create `docs/archive/legacy_20260428/demos/reproduce_zeta_3.py` which runs all scenarios in a single command.
- **Value Report**: 
    - Generate `docs/reports/value_proposition_zeta_3.md` mapping functions to real-world impact.

## Non-Functional Requirements
- **Clean State**: Must support a `--reset` flag to wipe `memory`, `economy`, and `gateway` databases for a clean start.
- **Transparency**: Every step of the demonstration must produce verbose, human-readable logs in the console.

## Acceptance Criteria
- [ ] `reproduce_zeta_3.py` runs successfully from start to finish.
- [ ] TUI dashboard displays real-time "Gene Flow" and "EU Trends."
- [ ] A final report clearly explains "Why this project matters."

## Out of Scope
- Production deployment to cloud clusters (Local simulation only).
- GUI development (TUI remains the primary interface).
