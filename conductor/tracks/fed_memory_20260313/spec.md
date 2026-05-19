---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Federated Memory Realization (TRK-FED_MEM)

## Overview
Industrial-grade hardening of the B-OS Federated Memory system. This track transforms the existing research-level CRDT implementation into a resilient, high-performance synchronization engine capable of handling long offline periods and complex brain-split merges.

## Functional Requirements
- **Vectorized Incremental Sync**: Implement a synchronization protocol that only transfers diffs (incremental updates). Use vectorized indexing to efficiently identify and package new or updated facts.
- **Hybrid Sync Strategy**:
    - **Real-time**: Push high-importance facts immediately.
    - **Periodic**: Batch sync lower-priority data at fixed intervals.
    - **On-Demand**: Pull specific knowledge domains when queried.
- **Advanced Conflict Resolution (Comprehensive Judgment)**:
    - A resolution engine that prioritizes facts based on timestamps (LWW), source reputation, and fact importance.
    - Causal tracking for critical architectural or genomic facts.
- **Observability TUI**: A new `sync-status` panel in `bos memory` to visualize:
    - Current fusion progress (Local vs. Global).
    - Peer node health and last-seen metrics.
    - Conflict resolution history.
- **Privacy Filters**: Tag-based rules to designate facts as `LOCAL`, `PEER-ONLY`, or `GLOBAL`.

## Non-Functional Requirements
- **Alignment Speed**: Knowledge alignment across all connected nodes must occur within 5 seconds of network restoration.
- **Native Integration**: Extend the existing SQLite-based `FactGraph` schema and leverage `bos://` URI routing for all federation traffic.
- **Decoupled Processing**: Use a middleware layer to handle vectorization and diffing to avoid blocking the Microkernel's critical path.

## Acceptance Criteria
- [ ] Nodes maintain full local functionality during network disconnection.
- [ ] Knowledge aligns across the network within 5s of reconnection.
- [ ] The `sync-status` panel displays accurate peer and progress data.
- [ ] Conflicts are resolved according to the "Comprehensive Judgment" rules without manual intervention.
- [ ] Privacy tags are strictly enforced (no leakage of `LOCAL` facts).
