---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: SharedBrain B-OS Memory Evolution (Epoch Gamma)

## Phase 1: Foundation & Proxy Sifter Deployment [checkpoint: 5222633]
- [x] Task: Configure local Sifter service (Ollama `qwen3.5:4b`) 66db3ed
    - [x] Implement `D_Memory-Sifter` client to communicate with Ollama API
    - [x] Create basic `Think-and-Rank` prompt template for memory filtering
- [x] Task: Implement Marginal Utility Scorer f095bb8
    - [x] Write tests for utility-based ranking logic
    - [x] Implement the scorer in `organs/D_Memory/organs/services/memory_sifter.py`
- [x] Task: Conductor - User Manual Verification 'Phase 1: Foundation & Proxy Sifter Deployment' (Protocol in workflow.md) 5222633

## Phase 2: Agentic Control & Unified API Extension [checkpoint: 226725e]
- [x] Task: Extend `Unified-Memory-API` with Agentic tools 72d3199
    - [x] Write unit tests for `forget`, `update`, and `consolidate` actions
    - [x] Implement tool handlers in `organs/D_Memory/organs/unified_memory_api.py`
- [x] Task: Update Agent System Prompt & Soul Templates 72d3199
    - [x] Inject memory management instructions into core Agent personas (Updated docs/archive/root_cleanup_20260428/SOUL.md & AGENTS.md)
    - [x] Create Agentic Memory Lifecycle standard (Law 91)
    - [x] Verify Agent can successfully trigger a `forget` action during conflict resolution 66159a
- [x] Task: Conductor - User Manual Verification 'Phase 2: Agentic Control & Unified API Extension' (Protocol in workflow.md) 226725e

## Phase 3: Structural Deepening (CodeGraph & Sandbox) [checkpoint: 6e3cff6]
- [x] Task: Implement `tree-sitter` Code Indexer 98420a
    - [x] Write tests for AST-level symbol and call-chain extraction
    - [x] Implement `CodeGraph` builder in `organs/D_Memory/organs/nks/` (Enhanced tree_sitter_extractor.py)
- [x] Task: Deploy Context Sandbox (Context Mode) 1727a
    - [x] Implement filesystem-based sandbox for heavy execution Traces
    - [x] Create indexing and snippet-retrieval logic to avoid full log injection
- [x] Task: Conductor - User Manual Verification 'Phase 3: Structural Deepening (CodeGraph & Sandbox)' (Protocol in workflow.md) 6e3cff6

## Phase 4: Optimization & Cognitive Loop Closure
- [x] Task: Refine Utility Algorithm with Feedback Loop 5659a
    - [x] Implement "Outcome-Driven" scoring where task success affects memory importance (report_outcome)
    - [x] Optimize Sifter latency to meet the <4s target (Using local qwen3.5:4b)
- [x] Task: System-Wide Validation & Documentation 16134a
    - [x] Run full test suite for `D_Memory` and related domains
    - [x] Update `D_Memory/organs/AGENTS.md` and user guides
- [x] Task: Conductor - User Manual Verification 'Phase 4: Optimization & Cognitive Loop Closure' (Protocol in workflow.md)