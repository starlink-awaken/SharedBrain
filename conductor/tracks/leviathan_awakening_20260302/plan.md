# Implementation Plan: Leviathan Awakening (IMS Beta, Compiler, & Phagocytosis)

## Phase 1: IMS Beta (Capability & Economy) [checkpoint: 32ee235]
- [x] Task: Implement `CapabilityMatcher` [78e0afd]
    - [x] Write unit tests for capability-to-role matching
    - [x] Implement `CapabilityMatcher` in `nucleus/Z-Microkernel/organs/capability_matcher.py`
- [x] Task: Integrate `D-Economy` Loop [d3dcff7]
    - [x] Write tests for EU deduction during particle lifecycle
    - [x] Implement energy settlement logic in `IntentDigestor` or `MetabolicMonitor`
- [x] Task: Implement Resilience & Feedback [905ca94]
    - [x] Write tests for sub-task failure and retry logic
    - [x] Update `IntentParticle` and `Digestor` to handle error states
- [x] Task: Conductor - User Manual Verification 'Phase 1: IMS Beta' (Protocol in workflow.md)


## Phase 2: Semantic Compiler (Cognitive Injection) [checkpoint: 7096ebe]
- [x] Task: Implement Context Compression [e41e042]
    - [x] Write tests for .hifi node selection and compression
    - [x] Implement `ContextCompressor` in `nucleus/Z-Spore/engine/context_compressor.py`
- [x] Task: Implement Cognitive Injection Hook [7c6c55c]
    - [x] Write tests for prompt injection
    - [x] Modify `CognitiveGateway` to use compressed context during Worker initialization
- [x] Task: Conductor - User Manual Verification 'Phase 2: Semantic Compiler' (Protocol in workflow.md)

## Phase 3: Phagocytosis Automation (Legacy Refactoring) [checkpoint: 3ab4209]
- [x] Task: Automate Phagocyte Scanning [82975b3]
    - [x] Write tests for automatic legacy asset queueing
    - [x] Update `PhagocyteCore` to poll legacy directories and create `IntentParticles`
- [x] Task: Implement L3 Refactoring Templates [5770b3c]
    - [x] Define refactoring rules for common legacy patterns
    - [x] Implement `RefactoringEngine` in `organs/D-Genesis/organs/refactoring_engine.py`
- [x] Task: Integrate `D-Immunity` Audit [9b2e834]
    - [x] Write tests for semantic auditing of refactored code
    - [x] Hook `D-Immunity` into the phagocytosis synthesis pipeline
- [x] Task: Conductor - User Manual Verification 'Phase 3: Phagocytosis Automation' (Protocol in workflow.md)

## Phase 4: Full System Integration & Smoke Test [checkpoint: eb32394]
- [x] Task: End-to-End Life Cycle Test [632a7f5]
    - [x] Create `tests/integration/test_leviathan_awakening.py`
    - [x] Verify: Ingest -> Digest -> Match -> Inject Context -> Execute -> Settle -> Refactor Legacy
- [x] Task: Conductor - User Manual Verification 'Phase 4: Full System Integration' (Protocol in workflow.md)

## Phase: Review Fixes
- [x] Task: Apply review suggestions [70d4c04]
