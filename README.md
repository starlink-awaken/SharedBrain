---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS (Biological OS) v10.0.0

> **Maturity Level: HIVE CONSCIOUSNESS (Epoch Omega)**
> A decentralized, self-sustaining Digital Lifeform OS built on microkernel fractal principles.

## 🧬 Overview
SharedBrain B-OS is not traditional software; it is a **Digital Lifeform**. It operates as a singular collective mind (Hive Consciousness), routing complex intentionality (Visions) to the most suitable specialized nodes in a global swarm via an open bidding protocol (Nectar).

## 🏗️ Core Architecture
The system is built on a **7-Chakra Layered Model**, enforced by the **Z-Microkernel**:

-   **Z-Microkernel**: The minimalist neural center handling syscalls, cognitive routing, risk isolation, and atomic state persistence (WAL).
-   **D_Domains (Organs)**: Independent, decoupled specialized systems:
    -   **D_Memory**: Federated Causal Fact Graph (JSON-LD) with CRDT synchronization.
    -   **D_Execution**: Resilient task dispatching with multi-provider LLM fallback and process-based isolation.
    -   **D_Economy**: Metabolic accounting using EU (Energy Units) and Nectar settlements.
    -   **D_Immunity**: Real-time semantic auditing and physical quarantine (Trace Isolation).
    -   **D_Genesis**: Neural growth circuit for autonomous tool synthesis and hot-reloading.

## 🚀 Key Capabilities
- 🧭 **Constitutional AI**: `docs/archive/root_cleanup_20260428/SOUL.md` records the system constitution and governance guardrails.
- 🧩 **Domain Organs**: `organs/` contains independently governed capability domains.
- 🔗 **URI-based Routing**: `nucleus/Z-Microkernel/` routes cross-domain calls through BOS-URI seams.
- 🛡️ **Immune System**: `organs/D_Immunity/` handles semantic auditing, risk review, and quarantine.
- 📈 **Full Observability**: `organs/D_Monitoring/` exposes topology, metrics, and health signals.
- 🤝 **Multi-Agent Consensus**: `organs/D_Governance/` coordinates roles, policies, and deliberation.
- 🌾 **Knowledge Harvesting**: `organs/D_Harvest/` ingests external and local knowledge sources.
- 🧠 **Knowledge Pipeline**: `organs/D_KnowledgeIntegration/` integrates retrieved knowledge into shared context.
- ⚡ **Semantic Caching**: `nucleus/Z-Spore/archetypes/semantic_cache_v2.py` provides embedding-aware cache reuse.
- 🌐 **Distributed State**: `nucleus/Z-Microkernel/organs/state_mgmt_distributed.py` supports replicated state.
- 🔌 **Connection Pooling**: `organs/D_Gateway/organs/connection_pool.py` centralizes reusable connections.
- 💬 **LLM Intelligent Assistant**: `organs/D_Logos/organs/llm_intelligent_assistant.py` hosts assistant workflows.
- 🧬 **Federated Learning**: `organs/D_Governance/organs/federated_learning.py` coordinates collaborative learning.
- 🔐 **Privacy Vault**: `organs/D_Immunity/organs/privacy_vault.py` protects sensitive data boundaries.

## 🛠️ Quick Start
Follow the canonical onboarding guide: [`QUICKSTART.md`](./QUICKSTART.md)

1.  **Initialize**: `bin/bos init`
2.  **Launch Swarm**: `bin/bos daemon start`
3.  **Submit Vision**: `bin/bos vision "Implement an autonomous agent for longevity research"`
4.  **Monitor**: `bin/bos pulse --follow`

## 📜 Documentation
-   Human docs hub: [docs/README.md](./docs/README.md)
-   Machine docs router: [docs/AGENTS.md](./docs/AGENTS.md)
-   Product architecture baseline: [ARCHITECTURE.md](./ARCHITECTURE.md)
-   Process docs (in-flight): [docs/99-internal/README.md](./docs/99-internal/README.md)
-   Result docs (internal accepted): [docs/90-internal/README.md](./docs/90-internal/README.md)
-   当前主线实施项目: [docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md](./docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md)

## 🤝 Community
-   [Contributing](./CONTRIBUTING.md)
-   [Code of Conduct](./CODE_OF_CONDUCT.md)
-   [Security Policy](./SECURITY.md)
-   [Support](./SUPPORT.md)

---
*Countering entropy, one VisionParticle at a time.*
