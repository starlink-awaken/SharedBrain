---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Deep System Health Check & Robustness Hardening

## Phase 1: Robust Orchestration & Pre-flight Checks [checkpoint: fb76407]
- [x] Task: Implement EU resource pre-allocation gates in `WorkerDispatcher` before task claim. dafc26a
- [x] Task: Refactor `SymphonyProtocolRunner` to enforce strict verification gates for all phase transitions (e.g., verifying physical output). 15b9926
- [x] Task: Conductor - User Manual Verification 'Phase 1: Robust Orchestration & Pre-flight Checks' (Protocol in workflow.md) fb76407

## Phase 2: Dynamic Execution Resilience [checkpoint: 793f55d]
- [x] Task: Implement dynamic synthesis strategy for `D_Memory` integration in `ClaudeWorker` (handle `IKnowledgeQueryService` unavailability gracefully). 63c55ab
- [x] Task: Refactor `LLMProviderFactory` and execution loop for dynamic LLM fallback (e.g., exponential backoff, failover to lightweight models). ddbb93c
- [x] Task: Introduce configurable Human-In-The-Loop (HITL) intervention for critical LLM failures (e.g., persistent 400/401 errors). 58e6e66
- [x] Task: Conductor - User Manual Verification 'Phase 2: Dynamic Execution Resilience' (Protocol in workflow.md) 793f55d

## Phase 3: Fault Tolerance & Scaling [checkpoint: ef82ecb]
- [x] Task: Implement Dead-Letter Queues (DLQ) in `TaskStore` for tasks exceeding `max_retries` to prevent bus deadlocks. 7b2192f
- [x] Task: Enhance concurrent worker scaling logic in `bos_daemon` to dynamically adjust pool size based on high-concurrency task bursts. 23e64fc
- [x] Task: Conductor - User Manual Verification 'Phase 3: Fault Tolerance & Scaling' (Protocol in workflow.md) ef82ecb

## Phase 4: Integration & Synthesis [checkpoint: 8b59fdf]
- [x] Task: Integrate new dynamic decisions (fallbacks, DLQ routings) into the TUI dashboard (`bin/bos_cli/tui/app.py`). d7f1fa0
- [x] Task: Run full system regression test with simulated hard crashes of primary LLM and central knowledge services. 18d2ac7
- [x] Task: Conductor - User Manual Verification 'Phase 4: Integration & Synthesis' (Protocol in workflow.md) 8b59fdf