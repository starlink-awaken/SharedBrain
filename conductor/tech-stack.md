---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain B-OS: Technology Stack

## Core Language & Runtime
*   **Programming Language:** Python (>=3.10)
    *   *Rationale:* High flexibility for AI agent scripting, data processing, and rapid architectural iteration.

## Frameworks & Services
*   **Backend Framework:** FastAPI / Uvicorn
    *   *Rationale:* Provides a high-performance, asynchronous foundation for the `bos_daemon` to serve as the system's heartbeat and API gateway.
*   **Architecture Pattern:** Microkernel / Multi-Agent System (Symphony Protocol)
    *   *Rationale:* Enables high modularity, fault isolation, and specialized agent collaboration.

## Data & Persistence
*   **Database:** SQLite
    *   *Rationale:* Lightweight, file-based persistence ideal for local, decoupled domains like `D-Memory` and `D-Economy` without requiring external database servers.

## Future/Potential Integrations (Inferred)
*   **Vector Storage:** Potential future integration for semantic search within `D-Memory` (e.g., `sqlite-vec`).
*   **LLM Connectivity:** Interactions with local or remote Large Language Models (e.g., via `requests` or specific SDKs) for agent execution.