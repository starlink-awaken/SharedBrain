# Implementation Plan: Leviathan Evolution - Closing the Strategic Gap

## Phase 1: Metabolic Safety (DAG & Lock) [checkpoint: 3815d9d]
- [x] Task: Implement DAG Validation in `IntentDigestor` [2a0078d]
    - [x] Write unit tests for circular dependency detection
    - [x] Implement `MetabolicLock.validate_dag` using topological sort
- [x] Task: Implement Tiered Enforcement Logic [07dd307]
    - [x] Write tests for Fatal vs Warning responses
    - [x] Update `IntentDigestor.digest` to honor the `MetabolicLock` status
- [x] Task: Conductor - User Manual Verification 'Phase 1: Metabolic Safety' (Protocol in workflow.md)

## Phase 2: Cognitive Precision (Hybrid Search) [checkpoint: ab0cf00]
- [x] Task: Full bge-m3 Vector Indexing [1cf5e4e]
    - [x] Write tests for vector similarity retrieval
    - [x] Update `VectorIndexer` to batch-process all 1.6k+ system nodes
- [x] Task: Upgrade Cognitive Gateway to Hybrid Mode [a36c4f7]
    - [x] Write tests for hybrid retrieval (Topology + Vector)
    - [x] Refactor `CognitiveGateway` to merge results from `ContextCompressor` and `VectorIndexer`
- [x] Task: Conductor - User Manual Verification 'Phase 2: Cognitive Precision' (Protocol in workflow.md)

## Phase 3: Economic Alignment (Dynamic Budgeting) [checkpoint: e16ec00]
- [x] Task: Update Ledger to Token-Aware Model [bded43a]
    - [x] Write tests for token-based EU deduction
    - [x] Modify `EnergyLedger` schema and logic to accept token counts
- [x] Task: Implement Synapse Usage Reporting [a36c4f7]
    - [x] Write integration tests for real-time reporting
    - [x] Add post-call usage hook in `SynapseHub` to update `MetabolicMonitor`
- [x] Task: Conductor - User Manual Verification 'Phase 3: Economic Alignment' (Protocol in workflow.md)

## Phase 4: Evolutionary Depth (Logic Surgery) [checkpoint: 7c84ffc]
- [x] Task: Implement Surgery Pipeline in `RefactoringEngine` [e08bd4b]
    - [x] Define "Logic Compression" prompt axioms
    - [x] Implement `RefactoringEngine.perform_surgery` method
- [x] Task: Automate Archetype Extraction [3395b12]
    - [x] Write tests for pattern recognition and extraction
    - [x] Integrate `D-Genesis` to auto-commit extracted archetypes to `Z-Spore`
- [x] Task: Conductor - User Manual Verification 'Phase 4: Evolutionary Depth' (Protocol in workflow.md)

## Phase 5: Full System Integration & Benchmark [checkpoint: 11c30a8]
- [x] Task: End-to-End Strategic Verification [632a7f5]
    - [x] Create `tests/system/test_leviathan_evolution_full.py`
    - [x] Verify: Ingest -> Digest -> Match -> Inject Context -> Execute -> Settle -> Refactor Legacy
- [x] Task: Conductor - User Manual Verification 'Phase 5: System Integration' (Protocol in workflow.md)

## Phase: Review Fixes
- [x] Task: Apply review suggestions [3342bd4]
