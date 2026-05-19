---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Hive Market Parameter Tuning (TRK-040-EVO)

## Phase 1: Config Layer & Extraction [checkpoint: dbdd507]
- [x] Task: Create `config/core/market_params.json` (dbdd507) with current hardcoded defaults.
- [x] Task: Update `TaskAuctioneer` (dbdd507) to load weights from the config layer instead of constants.
- [x] Task: TDD - Verify that changing (dbdd507) the JSON file immediately alters the auction winner in a test.
- [x] Task: Conductor - User Manual Verification .Phase 1 (dbdd507): Config' (Protocol in workflow.md)

## Phase 2: Market Guards - Price Ceiling [checkpoint: 77fe7d5]
- [x] Task: Add `max_bid_price` (77fe7d5) to the `BatchRFP` data structure.
- [x] Task: Update `TaskAuctioneer.select_winner` (77fe7d5) to filter out bids exceeding the ceiling.
- [x] Task: TDD - Verify rejection (77fe7d5) of expensive bids.
- [x] Task: Conductor - User Manual Verification .Phase 2 (77fe7d5): Guards' (Protocol in workflow.md)

## Phase 3: Optimization - The Auto-Tuner [checkpoint: 4065d72]
- [x] Task: Implement `MarketTuner` (4065d72) class in `bin/ops/tune_market.py`.
    - [ ] Ability to run `run_optimization_test` programmatically.
    - [ ] Parameter sweep logic (varying epsilon and price weights).
- [x] Task: Run the tuner (4065d72) and find the "Sweet Spot" for Weighted Fairness.
- [x] Task: Conductor - User Manual Verification .Phase 3 (4065d72): Optimization' (Protocol in workflow.md)

## Phase 4: Final Governance & TUI [checkpoint: a4aee4b]
- [x] Task: Add "Market Weights" (a4aee4b) view to `bin/bos_cli/tui/app.py`.
- [x] Task: Final Regression (a4aee4b): Run end-to-end `fulfill_vision_federated` with optimized weights.
- [x] Task: Update `ARCHITECTURE.md` (a4aee4b) with the new Market Governance model.
- [x] Task: Conductor - User Manual Verification .Phase 4 (a4aee4b): Synthesis' (Protocol in workflow.md)
