---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Hive Associative Memory (Distributed Synapse) - (TRK-041-EVO)

## Overview
Enable SharedBrain B-OS nodes to perform "Swarm Association"—retrieving and utilizing relevant knowledge from the entire P2P network. This extends the local `DreamEngine` into a distributed "Hive Consciousness," allowing nodes to learn from the experiences of trusted neighbors in real-time.

## Functional Requirements
- **Distributed Semantic Querying**:
    - Implement a `SwarmMemoryClient` that broadcasts vector embeddings of the current task context to high-reputation neighbors.
    - Neighbor nodes utilize their local `MonteCarloSampler` (TRK-031) to find relevant facts and return them.
- **Weighted Association Algorithm**:
    - Integrate `ReputationLedger` (TRK-034) into the retrieval pipeline.
    - Final Relevance Score = `(Semantic Similarity * 0.7) + (Node Reputation * 0.3)`.
- **Hive Synapse Trigger**:
    - When a `LeadAgent` receives a Vision, it automatically initiates a background "Swarm Association" request.
    - Shared results are injected into the Agent's context as "External Wisdom."
- **Observability (TUI)**:
    - **Flash Notification**: A momentary highlight in the TUI when an association is found.
    - **Wisdom Tab**: A dedicated view showing the list of external facts retrieved and their sources.

## Non-Functional Requirements
- **Privacy Filtering**: Local facts tagged as `private` or `internal` MUST be excluded from distributed query results.
- **Latency Control**: Association requests must timeout within 1.5 seconds to avoid stalling the main Vision loop.

## Acceptance Criteria
- [ ] A node processing a Vision retrieves a matching fact from a simulated remote neighbor.
- [ ] The TUI displays a notification upon receiving "Swarm Wisdom."
- [ ] Reputation-weighted filtering successfully prioritizes facts from higher-trust nodes.

## Out of Scope
- Direct code execution of remote procedures (handled by TRK-038).
- Permanent storage of remote facts (results are transient for the current task).
