---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: 仿生反思与高级搜索 (TRK-031-EVO)

## Phase 1: The DreamEngine [checkpoint: b62483e]
- [ ] Task: Implement `DreamEngine` in `organs/D_Memory/organs/dream_engine.py`.
    - [ ] Add `scan_knowledge_clusters()` using vector distance.
    - [ ] Implement `synthesize_mental_model()` using cognitive gateway.
- [x] Task: Integrate with `EvolutionScheduler` (587a821) to trigger dreaming during idle cycles.
- [x] Task: TDD - Verify that clusters (e2c8341) of facts are summarized into a single mental model.
- [x] Task: Conductor - User Manual Verification .Phase 1 (b62483e): Dreaming' (Protocol in workflow.md)

## Phase 2: Monte Carlo Search [checkpoint: c93f235]
- [x] Task: Implement `MonteCarloSampler` (869cdee) in `organs/D_Memory/organs/utils/search_utils.py`.
    - [ ] Implement importance sampling for vector results.
    - [ ] Implement "ROI" (Region of Interest) identification for knowledge retrieval.
- [x] Task: Update `UnifiedMemoryAPI` (587a821) to use the new sampler for complex queries.
- [x] Task: TDD - Compare search (869cdee) relevance between old RAG and Monte Carlo sampling.
- [x] Task: Conductor - User Manual Verification .Phase 2 (c93f235): Advanced Search' (Protocol in workflow.md)

## Phase 3: Loop Closure & Viz
- [~] Task: Add `MentalModel` schema to `FactGraph`.
- [x] Task: Update TUI Dashboard (587a821) to show knowledge heatmap.
- [x] Task: Full integration test (587a821): Data Ingestion -> Fact Clustering -> Dreaming -> Mental Model Generation -> Advanced Search Retrieval.
- [x] Task: Conductor - User Manual Verification .Phase 3: Integration' (Protocol in workflow.md)
