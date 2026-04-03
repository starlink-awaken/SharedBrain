# Implementation Plan: System Risk Mitigation & Hardening (TRK-036-EVO)

## Phase 1: Persistence - State Checkpointing [checkpoint: 7b58241]
- [x] Task: Implement `StateSurgeon` (ff8bc47) helper in `nucleus/Z_Microkernel/infrastructure/instance_surgeon.py`.
    - [ ] Add `capture_state(instance)` and `restore_state(instance, data)` methods.
- [x] Task: Update `HotLoader` (78d1e2a) to use `capture_state` before performing an atomic swap.
- [x] Task: TDD - Verify that a class (78d1e2a) variable (e.g., `call_count`) survives a reload.
- [x] Task: Conductor - User Manual Verification .Phase 1 (7b58241): Persistence' (Protocol in workflow.md)

## Phase 2: Security - Federated Reputation
- [x] Task: Implement `ReputationGossip` (ede3bd7) in `organs/D_Gateway/organs/reputation_ledger.py`.
    - [ ] Create `sync_with_peer(peer_id, table)` logic.
    - [ ] Implement weighted average algorithm (Local Weight: 0.6, Peer Weight: 0.4).
- [~] Task: Integrate with `D_Gateway` cron loop for periodic table exchange.
- [ ] Task: TDD - Verify that a node's reputation score converges across the swarm.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Consensus' (Protocol in workflow.md)

## Phase 3: Accountability - Gene Monetization
- [ ] Task: Implement `NectarPaymentBridge` in `organs/D_Economy/organs/nectar_payment_bridge.py`.
- [ ] Task: Hook `GeneReceiver` into the payment bridge.
    - [ ] Successful auto-load -> 10.0 Nectar transfer.
    - [ ] Failed load/Deliberation -> No transfer.
- [ ] Task: TDD - Verify EU/Nectar balances after a simulated inheritance.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Accountability' (Protocol in workflow.md)

## Phase 4: Final Hardening & Global Regression
- [ ] Task: Enable "Safety-First" mode by default in `nucleus/Z_Microkernel/syscall/sovereign_shield.py`.
- [ ] Task: Full end-to-end regression: "Distill -> Gossip -> Pay -> Reload -> State Check" cycle.
- [ ] Task: Update `ARCHITECTURE.md` with the new State-Persistence and Federated-Trust models.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Synthesis' (Protocol in workflow.md)
