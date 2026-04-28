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
*   **Networking:** httpx (HTTP/RPC)
    *   *Rationale:* Enables transparent cross-node `bos://` URI routing and distributed task execution.
*   **P2P Discovery:** Kademlia DHT (XOR Metric)
    *   *Rationale:* Provides a decentralized, robust node discovery mechanism without relying on local broadcast or static registries.
*   **Distributed Orchestration:** Auction-based Task Routing (HCRP)
    *   *Rationale:* Optimizes swarm resource allocation using a competitive bidding process weighted by reputation and price.
*   **Concurrency Safety:** Distributed State Lock (Kademlia-based)
    *   *Rationale:* Prevents race conditions and double-spending across federated nodes during Nectar settlements.
*   **Swarm Sharing:** Gossip Push Protocol & GenePackage Standard
    *   *Rationale:* Facilitates high-velocity propagation of evolved logic across the P2P network using trust-aware broadcasting.
*   **Ecosystem Protocol:** Model Context Protocol (MCP)
    *   *Rationale:* Standardizes tool and resource sharing between B-OS and the wider AI ecosystem (e.g., Cursor, Claude).
*   **Autonomous Monitoring:** HealthThresholdTrigger & MetricsOracle
    *   *Rationale:* Bridges real-time observability with automated recovery, enabling the D_Genesis -> D_Logos self-healing loop.
*   **Autonomous Tool Evolution:** Neural Tool Factory (D_Genesis)
    *   *Rationale:* Synthesizes and hot-reloads missing functional tools (e.g., `biomarker_integrator.py`) based on real-time task needs. Verified 2026.04.27 during Longevity Sentinel stress test.
*   **CLI & TUI Framework:** argparse, Rich, Textual & Plotext
    *   *Rationale:* Powers the Omni-UX paradigm. `argparse` is heavily refactored for sub-second lazy loading, while `Rich` provides fallback aesthetics. `Textual/Plotext` power the Holographic Dashboard for real-time visualization of life-signs (EU, Nectar, Quarantine status). All outputs guarantee programmatic consistency via `--json`.
*   **Immunity Enforcement:** TraceAnalyzer & BaseMembrane Shield
    *   *Rationale:* Real-time, trace-based anomaly detection (RPS, Burst, Depth). Leverages the `BaseMembrane` interceptor to physically block quarantined execution paths using the `X-BOS-Immunity-Shield` protocol header.
*   **Governance Engine:** CommitteeHall (Multi-Agent Deliberation)
    *   *Rationale:* Facilitates formal RFC review and weighted voting among specialized agent roles, providing a structured consensus layer for autonomous architectural evolution.
*   **Architecture Pattern:** Microkernel / Multi-Agent System (Symphony Protocol)
    *   *Rationale:* Enables high modularity, fault isolation, and specialized agent collaboration.
*   **Layer Isolation (v1.4.0+):** Enforces strict boundaries where Organs (L2) communicate with Nucleus (L0/L1) via dedicated Facades (e.g., PathResolverFacade, DNAFacade, NodeRegistryFacade). Foundational components (Paths, Membrane) reside in L0 Z-Spore to prevent upward and circular dependencies.
*   **Concurrency Management:** Python asyncio & Two-level Resource Locking (asyncio.Lock + SQLite WAL)
    *   *Rationale:* Facilitates high-concurrency agent dispatching while maintaining atomic resource integrity and non-blocking I/O.
*   **Dynamic Worker Scaling:** Backlog-aware Pool Controller (S-CPU)
    *   *Rationale:* Automatically expands the worker process pool (up to 8) during task bursts and shrinks to idle baseline (4), optimizing resource utilization.
*   **Performance Optimization**: Throttled Metabolic Reporting & Load Caching. Features **Micro-EU Precision** (10^-6) for granular resource accounting.

    *   *Rationale:* Minimizes overhead on the critical path by reducing OS syscall frequency and batching economy updates.
*   **Storage Chakras:** SQLite with AsyncDBQueue (Batch Writing)
    *   *Rationale:* Eliminates "database is locked" errors during high-frequency trace and audit logging via background write-ahead queues.
*   **Universal Storage DAL:** IRelationalProvider, IKVProvider, IBlobProvider interfaces
    *   *Rationale:* Abstracts physical storage engines (SQLite, LocalFS) to prepare for true distributed storage environments (e.g. TiDB, Redis, S3).

## Data & Persistence
*   **Database:** SQLite (>= 3.38)
    *   *Rationale:* Lightweight, file-based persistence ideal for local, decoupled domains like `D_Memory` and `D_Economy` (requires `unixepoch` support). Leverages **JSON1 + Recursive CTE** for high-performance, dependency-free Fact Graph logic.
*   **Semantic Indexing:** bge-m3 Vector Embeddings (via Ollama)
    *   *Rationale:* Provides high-dimensional semantic search capability for hybrid context retrieval.
*   **Meaning Representation:** JSON-LD (JSON for Linked Data)
    *   *Rationale:* Provides a standardized format for representing the system ontology and semantic annotations, facilitating future swarm gene exchange.

## Infrastructure & Tools
*   **Resilient LLM Execution:** Multi-provider Synapse Hub (Ollama, LMStudio, Anthropic) with **Exponential Backoff & Jitter**.
    *   *Rationale:* Ensures 99.9% uptime for cognitive tasks by automatically failing over across the provider priority list and handling transient API rate limits.
*   **Version Control & Sandboxing:** Git (Worktree mechanism)
    *   *Rationale:* Utilized for creating lightweight, isolated physical workspaces for long-running agent tasks, allowing for state snapshotting and "time-travel" rollbacks.

## Future/Potential Integrations (Inferred)
*   **LLM Connectivity:** Multi-provider Synapse Hub (Ollama, LMStudio, Groq, DeepSeek) with real-time token-aware usage reporting.
*   **Vector Storage:** LanceDB with automated **IVF-PQ indexing** (Optimized for 384-dim vectors, P95 < 20ms at scale).
*   **Knowledge Consistency:** Foundation for distributed sync using **LWW-Element-Set (CRDT)**.
