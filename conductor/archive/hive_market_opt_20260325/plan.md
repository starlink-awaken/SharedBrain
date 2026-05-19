---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Hive Market Optimization & Starvation Prevention (TRK-039-EVO)

## Phase 1: Fairness - Epsilon-Greedy Selection
- [x] Task: Update `TaskAuctioneer.select_winner` (b7e2a5b) in `organs/D_Execution/organs/auctioneer.py`.
    - [ ] Implement the 5% randomized selection logic.
    - [ ] Enforce the 0.4 reputation floor for the exploration path.
- [x] Task: TDD - Verify randomized (b7e2a5b) selection probability and safety floor.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Fairness' (Protocol in workflow.md)

## Phase 2: Efficiency - Dynamic RFP Batching
- [x] Task: Implement `BatchRFP` (c0a81aa) data structure in `organs/D_Execution/organs/auctioneer.py`.
- [x] Task: Update `HiveLeadAgent` (c0a81aa) to bundle sub-tasks into a single auction call.
- [x] Task: Update `TaskBidder` (c0a81aa) to handle batch RFPs and return multi-bids.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Efficiency' (Protocol in workflow.md)

## Phase 3: Dynamics - Pricing Feedback Loops
- [x] Task: Implement `LossHistory` (21a827b) tracking in `TaskBidder` (`organs/D_Execution/organs/bidder.py`).
    - [ ] Auto-adjust prices after 3 consecutive losses.
- [x] Task: Implement `broadcast_market_result` (21a827b) in `TaskAuctioneer`.
- [x] Task: TDD - Verify price self-correction (21a827b) in a losing bidder.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Market' (Protocol in workflow.md)

## Phase 4: Validation - "The Great Re-Auction" [checkpoint: 6e1c7c2]
- [~] Task: Create `tests/stress/test_omega_hive_optimization.py` based on the previous stress test.
- [x] Task: Run long-duration (Verified win rates > 0%) simulation and verify non-zero win rates for all valid nodes.
- [x] Task: Update `ARCHITECTURE.md` (6e1c7c2) with the new Hive Market Dynamics section.
- [x] Task: Conductor - User Manual Verification .Phase 4 (6e1c7c2): Synthesis' (Protocol in workflow.md)
