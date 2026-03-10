# Implementation Plan: SharedBrain B-OS Memory Evolution (Epoch Gamma)

## Phase 1: Foundation & Proxy Sifter Deployment [checkpoint: 5222633]
- [x] Task: Configure local Sifter service (Ollama `qwen3.5:4b`) 66db3ed
    - [x] Implement `D-Memory-Sifter` client to communicate with Ollama API
    - [x] Create basic `Think-and-Rank` prompt template for memory filtering
- [x] Task: Implement Marginal Utility Scorer f095bb8
    - [x] Write tests for utility-based ranking logic
    - [x] Implement the scorer in `organs/D-Memory/organs/services/memory_sifter.py`
- [x] Task: Conductor - User Manual Verification 'Phase 1: Foundation & Proxy Sifter Deployment' (Protocol in workflow.md) 5222633

## Phase 2: Agentic Control & Unified API Extension
- [ ] Task: Extend `Unified-Memory-API` with Agentic tools
    - [ ] Write unit tests for `forget`, `update`, and `consolidate` actions
    - [ ] Implement tool handlers in `organs/D-Memory/organs/unified_memory_api.py`
- [ ] Task: Update Agent System Prompt & Soul Templates
    - [ ] Inject memory management instructions into core Agent personas
    - [ ] Verify Agent can successfully trigger a `forget` action during conflict resolution
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Agentic Control & Unified API Extension' (Protocol in workflow.md)

## Phase 3: Structural Deepening (CodeGraph & Sandbox)
- [ ] Task: Implement `tree-sitter` Code Indexer
    - [ ] Write tests for AST-level symbol and call-chain extraction
    - [ ] Implement `CodeGraph` builder in `organs/D-Memory/organs/nks/`
- [ ] Task: Deploy Context Sandbox (Context Mode)
    - [ ] Implement filesystem-based sandbox for heavy execution Traces
    - [ ] Create indexing and snippet-retrieval logic to avoid full log injection
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Structural Deepening (CodeGraph & Sandbox)' (Protocol in workflow.md)

## Phase 4: Optimization & Cognitive Loop Closure
- [ ] Task: Refine Utility Algorithm with Feedback Loop
    - [ ] Implement "Outcome-Driven" scoring where task success affects memory importance
    - [ ] Optimize Sifter latency to meet the <4s target
- [ ] Task: System-Wide Validation & Documentation
    - [ ] Run full test suite for `D-Memory` and related domains
    - [ ] Update `D-Memory/organs/AGENTS.md` and user guides
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Optimization & Cognitive Loop Closure' (Protocol in workflow.md)