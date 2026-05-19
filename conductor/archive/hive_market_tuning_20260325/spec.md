---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Hive Market Parameter Tuning & Governance (TRK-040-EVO)

## Overview
Elevate hardcoded market coefficients to a unified configuration layer and implement an automated tuning system. This ensures the Hive market remains balanced (Weighted Fairness) and can adapt to changing swarm conditions without code changes.

## Functional Requirements
- **Configurable Market Logic**:
    - Move `epsilon`, `weight_reputation`, `weight_price`, and `reputation_floor` to `config/core/market_params.json`.
    - Support dynamic reloading of these parameters via `bos://sys/config/market`.
- **Auto-Tuning Engine**:
    - Implement `MarketTuner` in `bin/ops/tune_market.py`.
    - The tuner will run 5-10 iterations of the stress test with varying weights and output a "Gini Coefficient" (Inequality Metric) for each.
- **Price Ceiling Enforcement**:
    - Implement a `max_nectar_price` constraint in RFPs. Bids exceeding the ceiling are automatically invalid.
- **Weighted Fairness Model**:
    - Default target distribution: `node-rich` < 40%, `node-expert` ~ 30%, others > 30% combined.

## Non-Functional Requirements
- **Observability**: The TUI must reflect the currently active market weights.
- **Performance**: Parameter lookups must be cached to avoid I/O overhead during high-frequency auctions.

## Acceptance Criteria
- [ ] `market_params.json` successfully controls `TaskAuctioneer` behavior.
- [ ] `tune_market.py` identifies a parameter set that achieves the Weighted Fairness target.
- [ ] Price ceiling successfully rejects an over-priced bid in a unit test.

## Out of Scope
- Implementing a real-time DAO for voting on these parameters (manual operator override for now).
