---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Deep System Health Check & Robustness Hardening (v10.x.x)

## Overview
This track addresses all potential failure points, edge cases, and architectural friction discovered during the real-mode physical verification phase of the SharedBrain B-OS. The goal is to enforce absolute stability, robust error handling, and guaranteed execution outcomes across the orchestration, execution, and memory domains.

## Functional Requirements
- **Dynamic Knowledge Degradation (FactGraph):** Implement a dynamic synthesis strategy for `D_Memory` integration. If the central `IKnowledgeQueryService` is unreachable, workers must seamlessly fall back to local semantic caches or proceed with contextual warnings, preventing hard crashes during task processing.
- **Dynamic LLM Fallback & HITL:** Refactor the `LLMProviderFactory` and execution loop to support context-aware, dynamic fallback strategies (e.g., exponential backoff for rate limits, failing over to lighter models for syntax tasks). Introduce configurable Human-In-The-Loop (HITL) intervention for critical failures (like persistent 400/401 errors on 35B models).
- **Orchestration Robustness:**
    - **Resource Pre-allocation:** Implement pre-flight checks to ensure workers have sufficient EU budgets *before* claiming tasks to prevent mid-execution starvation.
    - **Dead-Letter Queues (DLQ):** Route repeatedly failing tasks to a DLQ to prevent message bus deadlocks and allow for asynchronous inspection.
    - **Strict Verification Gates:** The `SymphonyProtocolRunner` must enforce that every phase transition is backed by a verifiable, physical output (e.g., a file modification, a new DB record) from a real worker.
    - **Concurrent Worker Scaling:** Enhance the automatic scaling mechanism for pool workers (`worker_p_*`) to handle high-concurrency task bursts efficiently, alleviating bottlenecks on single implementation specialists like `ClaudeWorker`.

## Non-Functional Requirements
- **Resilience:** The system must survive complete sub-system outages (e.g., LLM server crashes, database locks) and recover gracefully.
- **Observability:** All dynamic decisions (fallbacks, degradations, DLQ routings) must be transparently logged and visible via the TUI dashboard.

## Acceptance Criteria
- A simulated hard crash of the primary LLM model triggers the correct dynamic fallback or HITL prompt without stalling the task queue.
- Tasks submitted with insufficient EU budgets are immediately rejected at the pre-allocation gate, not during execution.
- Failing tasks correctly migrate to the DLQ after `max_retries`.
- Disabling the `IKnowledgeQueryService` does not prevent workers from successfully executing implementation tasks.

## Out of Scope
- Adding entirely new product features unrelated to system stability or execution robustness.