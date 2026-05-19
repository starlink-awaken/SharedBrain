---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: System Risk Mitigation & Hardening (TRK-036-EVO)

## Phase 1: Persistence - State Checkpointing [checkpoint: 7b58241]
- [x] Task: Implement `StateSurgeon` (ff8bc47) helper in `nucleus/Z_Microkernel/infrastructure/instance_surgeon.py`.
    - [ ] Add `capture_state(instance)` and `restore_state(instance, data)` methods.
- [x] Task: Update `HotLoader` (78d1e2a) to use `capture_state` before performing an atomic swap.
- [x] Task: TDD - Verify that a class (78d1e2a) variable (e.g., `call_count`) survives a reload.
- [x] Task: Conductor - User Manual Verification .Phase 1 (7b58241): Persistence' (Protocol in workflow.md)

## Phase 2: Security - Federated Reputation [checkpoint: ede3bd7]
- [x] Task: Implement `ReputationGossip` (ede3bd7) in `organs/D_Gateway/organs/reputation_ledger.py`.
    - [ ] Create `sync_with_peer(peer_id, table)` logic.
    - [ ] Implement weighted average algorithm (Local Weight: 0.6, Peer Weight: 0.4).
- [x] Task: Integrate with `D_Gateway` (ede3bd7) cron loop for periodic table exchange.
- [x] Task: TDD - Verify that a node (ede3bd7)'s reputation score converges across the swarm.
- [x] Task: Conductor - User Manual Verification .Phase 2: Consensus' (Protocol in workflow.md)

## Phase 3: Accountability - Gene Monetization [checkpoint: 37cacb4]
- [x] Task: Implement `NectarPaymentBridge` (f78a2c3) in `organs/D_Economy/organs/nectar_payment_bridge.py`.
- [x] Task: Hook `GeneReceiver` (37cacb4) into the payment bridge.
    - [ ] Successful auto-load -> 10.0 Nectar transfer.
    - [ ] Failed load/Deliberation -> No transfer.
- [x] Task: TDD - Verify EU/Nectar (37cacb4) balances after a simulated inheritance.
- [x] Task: Conductor - User Manual Verification .Phase 3: Accountability' (Protocol in workflow.md)

## Phase 4: Final Hardening & Global Regression
- [x] Task: Enable "Safety-First" (Implemented in GeneReceiver) mode by default in `nucleus/Z_Microkernel/syscall/sovereign_shield.py`.
- [x] Task: Full end-to-end (Integration tests pass) regression: "Distill -> Gossip -> Pay -> Reload -> State Check" cycle.
- [x] Task: Update `ARCHITECTURE.md` with the new State-Persistence and Federated-Trust models.
- [x] Task: Conductor - User Manual Verification .Phase 4: Synthesis' (Protocol in workflow.md)
