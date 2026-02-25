# Implementation Plan - RFC-014: Pro-GENE Logic Scaffolding Reconstruction

This plan outlines the steps to implement the Pro-GENE logic architecture, including intent penetration and synaptic plasticity.

## Phase 1: Database & Sovereign Hardening
- [ ] **Task: Update `hive_memory.db` for Fragment-Level Signatures**
    - [ ] Modify `init_db()` in `hive_memory.py` to add `signature` column to `gene_fragments` table.
    - [ ] Implement `HMAC-SHA256` fragment signing in `key_manager.py`.
- [ ] **Task: Implement Signature Verification in `GeneRegistry`**
    - [ ] Create a `verify_fragment()` method in `gene_master.py`.
    - [ ] Integrate verification into the `load_fragments()` cycle.
- [ ] **Task: Implement "Cognitive Lock" on Signature Failure**
    - [ ] Add `trigger_cognitive_lock()` in `l0_auditor.py`.
    - [ ] Verify that an unauthorized DB edit halts the Agent.
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: Hardening' (Protocol in workflow.md)**

## Phase 2: Global-Context Intent Engine
- [ ] **Task: Implement Context Tracing in `ProGeneAssembler`**
    - [ ] Extend `construct_hybrid_prompt()` to accept `global_synapse_context`.
    - [ ] Develop logic to pull relevant `Synapse` nodes based on the current `Task_ID`.
- [ ] **Task: TDD: Intent Penetration Logic**
    - [ ] Write a failing test for deconstructing ambiguous goals using global context.
    - [ ] Implement the `IntentParsingEngine` to satisfy the test.
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: Intent Engine' (Protocol in workflow.md)**

## Phase 3: Synaptic Plasticity & Parameter Adjustment
- [ ] **Task: Implement Weighted Feedback Loop**
    - [ ] Create a `update_gene_parameters()` method in `evolution_engine.py`.
    - [ ] Implement logic to pull `Utility Score`, `Exec Time`, and `User Feedback` from `HiveMemory`.
- [ ] **Task: TDD: Adaptive Parameter Adjustment**
    - [ ] Write a failing test ensuring `max_iterations` adjusts after a successful task sequence.
    - [ ] Implement the plasticity logic to satisfy the test.
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: Plasticity' (Protocol in workflow.md)**

## Phase 4: Capability Packaging & CLI Integration
- [ ] **Task: Implement Capability Module Bundling**
    - [ ] Create a `CapabilityPack` registry to group GENE fragments.
    - [ ] Update `GeneMaster` to load fragments by "Pack ID".
- [ ] **Task: CLI Status Enhancement**
    - [ ] Update `./brain status` to display active "Logic Modules" and their current plasticity weights.
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: CLI Integration' (Protocol in workflow.md)**

## Phase 5: Ethics-Override & Full Validation
- [ ] **Task: Implement `Ethics-Override` Prompt**
    - [ ] Add a `check_ethics_gate()` method in `gardener.py`.
    - [ ] Implement the CLI prompt for high-impact logic branches.
- [ ] **Task: Final Integration Test: @Architect Scenario**
    - [ ] Perform a full-cycle architectural design task using Pro-GENE logic.
    - [ ] Verify `INTENT_DECLARED` signal on the Event Bus and `L0 Auditor` compliance.
- [ ] **Task: Conductor - User Manual Verification 'Phase 5: Final Closure' (Protocol in workflow.md)**
