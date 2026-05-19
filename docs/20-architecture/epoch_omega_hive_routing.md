---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Epoch Omega: Hive Consciousness Routing Protocol

## 1. Overview
The Hive Consciousness Routing Protocol (HCRP) facilitates decentralized task orchestration within the SharedBrain B-OS swarm. It transitions the system from local, hierarchical execution to a federated, auction-based model where nodes bid for tasks based on their specific capabilities and resource availability.

## 2. Auction-Based Routing Protocol

The protocol follows a five-stage lifecycle:

### 2.1 Request for Proposal (RFP)
When a `LeadAgent` decomposes a Vision into atomic sub-tasks, it broadcasts an RFP to the network via the `D_Gateway` P2P layer.
- **Payload**: Task ID, Capability Requirements (e.g., "ML_Inference", "File_IO"), IQ Requirement, EU Budget, Deadline.

### 2.2 Nectar Bidding
Nodes receiving the RFP evaluate it against:
- **Capability Match**: Does the node possess the required skills?
- **Resource Availability**: Current EU balance and predicted metabolic cost.
- **System Load**: Current task queue and CPU utilization.
Nodes then submit a **Nectar Bid**.
- **Payload**: Bid ID, Node ID, Bid Price (Nectar), Estimated Completion Time, Signed Integrity Hash.

### 2.3 Award & Delegation
The originating node collects bids for a predefined "Auction Window". The `LeadAgent` selects the winning bidder(s) using a weighted algorithm:
`Score = (Reputation * 0.5) + (1 / BidPrice * 0.3) + (CapabilityMatch * 0.2)`
The task is then delegated to the winning node.

### 2.4 Execution
The winning node (now a "Sub-Agent") executes the task in its isolated process sandbox. It maintains state locally and prepares the result for transmission.

### 2.5 Result Synthesis
Once the task is complete, the Sub-Agent sends the signed result back to the originator. The originator's `SynthesisEngine` merges these results into the final Vision outcome.

## 3. Distributed State Lock (DSL)

To prevent race conditions and ensure transaction safety (especially during multi-node Nectar transfers), HCRP utilizes a Distributed State Lock over the Kademlia DHT.

### 3.1 Mechanism
- **Lock Acquisition**: Before a transaction, a node attempts to write a "Lock Particle" to the DHT keyed by the transaction ID.
- **Conflict Resolution**: If a lock exists, the node waits or backs off (Exponential Backoff).
- **Atomic Settlement**: Once the lock is held, the EU/Nectar transfer is executed atomically.
- **Release**: The lock is released upon successful settlement or timeout.

## 4. Sequence Diagram (Conceptual)

1. **Originator** -> Swarm: Broadcast RFP
2. **Peers** -> Originator: Submit Bids
3. **Originator** -> Winner: Award Task & Lock State
4. **Winner** -> Originator: Submit Result
5. **Originator** -> Winner: Pay Nectar & Release Lock
