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
*   **Concurrency Management:** Python ThreadPoolExecutor & SQLite Pessimistic Locking
    *   *Rationale:* Facilitates parallel agent dispatching while maintaining atomic resource integrity via lease-based BOS-URI locks.

## Data & Persistence
*   **Database:** SQLite
    *   *Rationale:* Lightweight, file-based persistence ideal for local, decoupled domains like `D-Memory` and `D-Economy` without requiring external database servers.
*   **Semantic Indexing:** bge-m3 Vector Embeddings (via Ollama)
    *   *Rationale:* Provides high-dimensional semantic search capability for hybrid context retrieval.

## Future/Potential Integrations (Inferred)
*   **LLM Connectivity:** Multi-provider Synapse Hub (Ollama, LMStudio, Groq, DeepSeek) with real-time token-aware usage reporting.
*   **Vector Storage:** Potential future integration for high-performance vector search (e.g., `sqlite-vec`).
