# Implementation Plan: Hive Market Parameter Tuning (TRK-040-EVO)

## Phase 1: Config Layer & Extraction
- [ ] Task: Create `config/core/market_params.json` with current hardcoded defaults.
- [ ] Task: Update `TaskAuctioneer` to load weights from the config layer instead of constants.
- [ ] Task: TDD - Verify that changing the JSON file immediately alters the auction winner in a test.
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Config' (Protocol in workflow.md)

## Phase 2: Market Guards - Price Ceiling
- [ ] Task: Add `max_bid_price` to the `BatchRFP` data structure.
- [ ] Task: Update `TaskAuctioneer.select_winner` to filter out bids exceeding the ceiling.
- [ ] Task: TDD - Verify rejection of expensive bids.
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Guards' (Protocol in workflow.md)

## Phase 3: Optimization - The Auto-Tuner
- [ ] Task: Implement `MarketTuner` class in `bin/ops/tune_market.py`.
    - [ ] Ability to run `run_optimization_test` programmatically.
    - [ ] Parameter sweep logic (varying epsilon and price weights).
- [ ] Task: Run the tuner and find the "Sweet Spot" for Weighted Fairness.
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Optimization' (Protocol in workflow.md)

## Phase 4: Final Governance & TUI
- [ ] Task: Add "Market Weights" view to `bin/bos_cli/tui/app.py`.
- [ ] Task: Final Regression: Run end-to-end `fulfill_vision_federated` with optimized weights.
- [ ] Task: Update `ARCHITECTURE.md` with the new Market Governance model.
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Synthesis' (Protocol in workflow.md)
