---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Epoch Delta Core Evolution

## Phase 1: Multi-Process Orchestration & IPC
Upgrade the system's "Heartbeat" to support true process-level isolation.

- [~] Task: Implement `WorkerProcessPool` in `bos_daemon` to manage worker lifecycles.
- [ ] Task: Create `AsyncIPCGateway` using Unix Sockets for daemon-worker communication.
- [ ] Task: Refactor `D_Execution` to dispatch tasks into the process pool.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Multi-Process' (Protocol in workflow.md)

## Phase 2: D_Gateway - Kademlia DHT Discovery
Build the "Nervous System" for global node awareness.

- [ ] Task: Implement Kademlia routing table and RPC (PING, STORE, FIND_NODE, FIND_VALUE).
- [ ] Task: Implement UDP Hole Punching logic for NAT traversal.
- [ ] Task: Integrate DHT into `D_Gateway/p2p_discovery.py`.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: DHT Discovery' (Protocol in workflow.md)

## Phase 3: D_Memory - CRDT Knowledge Synchronization
Ensure the "Collective Memory" is consistent across the swarm.

- [ ] Task: Implement `LWW-Register` and `Add-Set` CRDT components in `D_Memory/organs/core/`.
- [ ] Task: Implement `KnowledgeGossipProtocol` for periodic state synchronization.
- [ ] Task: Update `FactGraph` to utilize CRDT logic for multi-node merges.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: CRDT Sync' (Protocol in workflow.md)

## Phase 4: D_Economy - Metabolic AMM Pricing
Activate the "Market Hand" for self-optimizing resource allocation.

- [ ] Task: Implement `MetabolicAMM` engine to calculate real-time Nectar rewards.
- [ ] Task: Implement dynamic EU allocation logic in `EnergyLedger`.
- [ ] Task: Connect AMM feedback loops to task submission and worker incentives.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: AMM Pricing' (Protocol in workflow.md)

## Phase 5: Distributed System Verification
Verify the entire swarm behaves as a single cohesive lifeform.

- [ ] Task: Create a distributed test harness (multi-node simulation).
- [ ] Task: Validate e2e: Task submission on Node A -> Execution on Node B -> Memory sync to Node C.
- [ ] Task: Perform Rule-A aesthetics and metadata audit for all new components.
- [ ] Task: Conductor - User Manual Verification 'Phase 5: Final Validation' (Protocol in workflow.md)

## Phase: Review Fixes
- [x] Task: Apply review suggestions 48f40bb73
