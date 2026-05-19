---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Hive Market Optimization & Starvation Prevention (TRK-039-EVO)

## Overview
Optimize the Epoch Omega auction system to reduce network overhead and ensure market fairness. This track addresses the "Starvation Risk" for non-expert nodes and "DHT Pressure" identified during the initial stress tests by introducing randomized exploration and batch processing.

## Functional Requirements
- **Starvation Prevention (Epsilon-Greedy)**:
    - Modify `TaskAuctioneer` to implement an epsilon-greedy selection strategy (epsilon = 0.05).
    - 95% of the time, the winner is chosen by the standard weighted algorithm.
    - 5% of the time, a random bidder with a Reputation Score > 0.4 is selected to encourage swarm diversity.
- **DHT Optimization (Dynamic Batching)**:
    - Implement a "Vision Batcher" that bundles multiple atomic sub-tasks from the same Vision into a single multi-task RFP.
    - Bidders can now submit "Multi-Bids" for the entire batch or specific items, reducing message counts by 60-80%.
- **Market Dynamics (Feedback Loops)**:
    - **Dynamic Pricing**: `TaskBidder` will implement a "Loss-Aversion" adjustment. After 3 consecutive losses, the node will slightly reduce its Nectar bid price (-5%) to stay competitive.
    - **Market Feedback**: `TaskAuctioneer` will broadcast an "Auction Result" summary (Winning Price/Reputation) to help losing bidders tune their internal models.
- **Safety**: 
    - The epsilon-exploration path strictly excludes nodes with a reputation score below 0.4 to prevent malicious injection during randomized windows.

## Non-Functional Requirements
- **Network Efficiency**: Reduce the number of DHT write operations per Vision by at least 50%.
- **Fairness**: Non-rich/non-expert nodes should achieve a non-zero win rate during long-running stress tests.

## Acceptance Criteria
- [ ] `TaskAuctioneer` unit tests verify that the 5% random selection occurs and respects the 0.4 rep floor.
- [ ] `TaskBidder` unit tests verify price reduction after consecutive losses.
- [ ] A new stress test demonstrates a win rate > 0% for `node-hungry` and `node-standard`.

## Out of Scope
- Implementing a real-time Nectar stock exchange or order book.
- Complex multi-round bargaining (stays single-shot auction).
