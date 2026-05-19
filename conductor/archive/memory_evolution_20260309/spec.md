---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SharedBrain B-OS Memory Evolution (Epoch Gamma)

## Overview
This track implements a next-generation memory architecture for SharedBrain B-OS, moving from passive semantic storage to an **"Active Cognitive Nervous System"**. It integrates utility-driven retrieval (MemSifter), autonomous lifecycle management (Agentic Memory), and code-structural awareness (GitNexus). The goal is to maximize the "Nectar/EU" efficiency of memory usage by offloading filtering to a local 4B thinking model and sandboxing high-volume context.

## Functional Requirements
1.  **Memory Offloading (Proxy Sifter)**:
    *   Deploy a dedicated `D_Memory-Sifter` service using local **Qwen 3.5-4B-Thinking** via Ollama.
    *   Implement a `Think-and-Rank` pipeline that analyzes task intent before retrieving fragments.
2.  **Agentic Lifecycle Control (Dual-Mode)**:
    *   Expose `bos://D_Memory/` tools: `store`, `forget`, `update`, and `consolidate` directly to Agents.
    *   Retain background `MemoryHarvestScheduler` for automated, non-interruptive experience distillation.
3.  **Code-Structural Nervous System (CodeGraph)**:
    *   Integrate `tree-sitter` for AST-level indexing of the codebase.
    *   Map function call chains and dependency clusters into the `FactGraph` for deeper architecture awareness.
4.  **Hybrid Context Sandboxing (Context Mode)**:
    *   Implement a "Sandbox-first" storage for high-volume execution logs (Traces).
    *   Agent retrieves only relevant "knowledge snippets" from the sandbox via an index, preventing context bloat.
5.  **Outcome-Driven Utility Filter**:
    *   Default retrieval to **Marginal Utility** (ranking based on task relevance reasoning).
    *   Provide a fallback/optional **Similarity-Driven** retrieval for broad semantic exploration.

## Non-Functional Requirements
-   **Inference Latency**: Sifting process should complete within **4 seconds** on local hardware.
-   **Context Efficiency**: Reduce average context usage for long-running tasks by **>50%** through sandboxing and filtering.
-   **Architectural Purity**: All new logic must reside within the `D_Memory` domain, strictly adhering to the Microkernel Fractal paradigm.
-   **Persistence**: Maintain SQLite WAL-based atomicity for all memory updates.

## Acceptance Criteria
- [ ] `qwen3.5:4b` successfully performs `Think-and-Rank` on a set of 20+ memory fragments.
- [ ] Agent can proactively call `forget` on a specific memory key to resolve cognitive conflicts.
- [ ] `tree-sitter` correctly indexes a new Python module and maps its call chain into `FactGraph`.
- [ ] Large log files (>100KB) are successfully sandboxed and only relevant error/success snippets are retrieved during diagnosis.
- [ ] Full test suite (`tests/unit/organs/D_Memory/`) passes with 100% success.

## Out of Scope
-   Migration of existing `memory.db` to a vector-only database (we remain hybrid).
-   Implementation of a multi-node shared memory fabric (remains single-node for Gamma).