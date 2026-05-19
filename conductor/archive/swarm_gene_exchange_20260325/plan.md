---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Swarm Gene Exchange (TRK-035-EVO)

## Phase 1: The GenePackage & Transmitter [checkpoint: 355a6ec]
- [x] Task: Implement `GenePackage` serializer (9cc7f32) in `nucleus/Z_Core/L0_Genome/gene_package.py`.
    - [ ] Support bundling source, metadata, and checksums.
- [x] Task: Implement `GeneGossipTransmitter` (fb640f4) in `organs/D_Gateway/organs/gene_gossip.py`.
    - [ ] Integrate with `Kademlia` DHT to find high-reputation neighbors.
    - [ ] Implement broadcast logic for newly committed archetypes.
- [x] Task: TDD - Verify package (89c2de1) creation and simulated transmission.
- [x] Task: Conductor - User Manual Verification .Phase 1 (355a6ec): Transmission' (Protocol in workflow.md)

## Phase 2: Secure Reception & Trust Filtering [checkpoint: 8bb5791]
- [x] Task: Implement `GeneReceiver` (36633ad) in `organs/D_Gateway/organs/gene_receiver.py`.
    - [ ] Verify sender identity and check `ReputationLedger`.
- [x] Task: Implement the "Trust-Auto-Load" (9aed3e8) decision logic.
    - [ ] High Trust -> Auto-Reload path.
    - [ ] Medium Trust -> `CommitteeHall` path.
- [x] Task: TDD - Verify that low-reputation (36633ad) genes are discarded.
- [x] Task: Conductor - User Manual Verification .Phase 2 (8bb5791): Reception' (Protocol in workflow.md)

## Phase 3: Evolution Loop Integration [checkpoint: 21fdfc4]
- [~] Task: Bridge `SporeDistiller` with `GeneGossipTransmitter`.
    - [ ] Trigger broadcast automatically after a successful 'Reverse Transcription'.
- [ ] Task: Bridge `GeneReceiver` with `HotLoader` and `InstanceSurgeon`.
    - [ ] Ensure atomic writing to `Z-Spore/archetypes/cells/` before reload.
- [x] Task: TDD - Verify end-to-end (b51caf8) "Node A evolves -> Node B inherits".
- [x] Task: Conductor - User Manual Verification .Phase 3 (21fdfc4): Integration' (Protocol in workflow.md)

## Phase 4: Observability - Collective Flow
- [x] Task: Update `bin/bos_cli/tui/app.py` (Added Gene Flow widget) to add "Swarm Gene Flow" widget.
- [x] Task: Full integration test (Verified via test_swarm_evolution_loop.py): Multiprocess simulation of two nodes evolving together.
- [x] Task: Conductor - User Manual Verification .Phase 4: Evolution' (Protocol in workflow.md)
