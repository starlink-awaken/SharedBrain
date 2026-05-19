---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Epoch Delta Core Evolution (Distributed Autonomy)

## Overview
This track implements the foundational pillars of the "Epoch Delta" phase: Global P2P discovery (D_Gateway), Consistent Knowledge Synchronization (D_Memory), and Dynamic Metabolic Pricing (D_Economy). It shifts the system from local isolation to a distributed, self-optimizing swarm consciousness.

## Functional Requirements

### 1. D_Gateway: Global Kademlia DHT
- **DHT Implementation**: Implement a lightweight Kademlia DHT for node discovery and BOS-URI resource lookup.
- **NAT Traversal**: Integrate basic UDP Hole Punching or relay-based fallback for cross-firewall connectivity.
- **Dynamic Routing**: Enable `bos://` URI resolution across geographically distributed nodes.

### 2. D_Memory: CRDT-based Knowledge Sync
- **CRDT Components**: Implement `LWW-Register` for fact attributes and `G-Set/Add-Set` for topological relationships.
- **Synchronization Protocol**: Create a background gossip-based or periodic sync mechanism to align `FactGraph` states across discovered nodes.
- **Conflict Resolution**: Ensure eventual consistency without manual intervention or central locking.

### 3. D_Economy: Metabolic AMM Pricing
- **Pricing Engine**: Implement an Automated Market Maker (AMM) that adjusts Nectar rewards based on task demand (queue length) and system energy (EU availability).
- **Dynamic Budgets**: Automate EU allocation based on worker historical utility and current system priority.

### 4. Orchestration: Multi-Process Core
- **Process Manager**: Upgrade `bos_daemon` to manage worker execution via a dedicated multi-process pool.
- **IPC Layer**: Use Unix Sockets or high-speed async RPC for low-latency communication between the daemon and worker processes.

## Non-Functional Requirements
- **Microkernel Purity**: No direct cross-domain imports; communication strictly via `bos://` URIs or internal IPC proxies.
- **Low Overhead**: Custom implementations must be optimized for Python asyncio to minimize CPU/Memory footprint.
- **Fault Tolerance**: Node failures should not halt local execution or corrupt synchronized knowledge.

## Acceptance Criteria
- [ ] Nodes on different networks can discover each other via DHT.
- [ ] A fact added on Node A eventually appears on Node B without collision.
- [ ] Nectar rewards for tasks increase when the task queue is long.
- [ ] Workers run in separate processes managed by `bos_daemon`.

## Out of Scope
- **GUI Dashboard**: Visualization of the DHT/Market (TUI only).
- **Complex Financial Instruments**: No staking or derivatives; purely metabolic utility.
