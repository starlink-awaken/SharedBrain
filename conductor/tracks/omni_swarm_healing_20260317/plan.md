# Implementation Plan: Omni-Sovereign Swarm & Proactive Healing (TRK-024-EVO)

## Phase 1: Swarm Infrastructure & Nectar AMM
- [x] Task: Implement `bos init --cluster` command logic for automated multi-node setup.
    - [x] Create CLI parser updates for the cluster flag.
    - [x] Implement automated P2P discovery and join sequence.
- [x] Task: Develop cross-node state synchronization protocol for Federated Memory.
    - [x] Implement incremental CRDT sync for cluster-wide consistency.
- [x] Task: Implement Nectar AMM core (Constant Product Market Maker) for autonomous EU trading.
    - [x] Create `NectarPool` logic for liquidity and price discovery.
    - [x] Integrate EU-to-Nectar exchange in the Federation Ledger.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Swarm Infrastructure' (Protocol in workflow.md)

## Phase 2: Universal Storage & Physical Isolation
- [ ] Task: Implement Universal Storage DAL (Relational, KV, Blob).
    - [ ] Define `IStorageProvider` interfaces.
    - [ ] Implement SQLiteRelationalProvider and FileBlobProvider.
    - [ ] Refactor `FactGraph` to utilize the new DAL.
- [ ] Task: Implement Cgroup-level physical resource isolation.
    - [ ] Develop Linux-native Cgroup v2 controller for CPU/MEM limits.
    - [ ] Implement cross-platform container-based isolation wrapper for Darwin support.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Storage & Isolation' (Protocol in workflow.md)

## Phase 3: Predictive Healing & Spontaneous Evolution
- [ ] Task: Integrate local ML anomaly detection for failure prediction.
    - [ ] Implement time-series data collector for metabolic metrics.
    - [ ] Integrate Ollama inference circuit for "Metabolic Storm" prediction.
- [ ] Task: Establish "Spontaneous Evolution" protocols.
    - [ ] Implement low-load detection and autonomous refactoring triggers.
    - [ ] Integrate Committee deliberation for auto-generated refactoring RFCs.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Proactive Evolution' (Protocol in workflow.md)
