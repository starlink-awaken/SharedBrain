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

Within the Workspace / DigitalBrainOS **family umbrella**, SharedBrain is the **trusted runtime control plane**: the **Workspace ecosystem control plane**, runtime kernel, governance plane, and operator console that coordinates adjacent substrates and services across the broader family. In this phase, the primary flagship surface is the **Agent OS Runtime Console**.

More specifically, SharedBrain is the **family-aware runtime console**: the governed runtime stage where one-way-in family intent becomes routed work, inspectable evidence, and durable result-home outcomes. Sibling projects such as KOS, Agora, gateway, agentmesh, MetaOS, eCOS, Forge, and bos-skill-cli therefore remain external capability systems that SharedBrain integrates and governs rather than absorbs.

SharedBrain is also the **operator home** of the family: the durable place where routed work, inspectable evidence, remembered context, and result-home objects converge after execution.

SharedBrain now hosts the **default research/result-home path** of the family: the first meaningful task where intent becomes orchestrated research, evidence, and durable follow-up work. In the current productization phase, this path is also the family-facing runtime-home surface: users enter here, complete work here, and continue from here.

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

This repository root explains what SharedBrain is and why the family default path lands here.
The shortest first-success command chain belongs in `QUICKSTART.md`.

When you need the official big-picture explanation, start with
[Unified product architecture and core journeys](./docs/00-overview/product-architecture-overview.md).
Use [Runtime core vs growth surfaces](./docs/00-overview/runtime-core-vs-growth-surfaces.md)
when deciding whether a capability belongs to the default runtime path or an opt-in growth surface.

Canonical runtime-home anchor: `bin/bos doctor` -> `bin/bos task submit --intent "<goal>"` -> `bin/bos results show <task_id>` -> `bin/bos pulse --follow`

> Runtime truth note: historical surfaces such as `bin/bos vision` remain compatibility-oriented and are not the primary runtime journey.

## 📜 Documentation
-   Human docs hub: [docs/README.md](./docs/README.md)
-   Machine docs router: [docs/AGENTS.md](./docs/AGENTS.md)
-   Unified product architecture and core journeys: [docs/00-overview/product-architecture-overview.md](./docs/00-overview/product-architecture-overview.md)
-   Runtime core vs growth surfaces: [docs/00-overview/runtime-core-vs-growth-surfaces.md](./docs/00-overview/runtime-core-vs-growth-surfaces.md)
-   Product architecture baseline: [PRODUCT_ARCHITECTURE.md](./PRODUCT_ARCHITECTURE.md)
-   Active debt tracker (SSOT): [docs/25-implementation/milestones/tech-debt-tracker.md](./docs/25-implementation/milestones/tech-debt-tracker.md)
-   当前主线实施项目（治理/路线图入口，非 operator 主路径）: [docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md](./docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md)
-   历史 HIVE-CONTINUUM 主线入口（supporting context）: [docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md](./docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md)
-   Process docs (in-flight): [docs/99-internal/README.md](./docs/99-internal/README.md)
-   Result docs (internal accepted): [docs/90-internal/README.md](./docs/90-internal/README.md)

## 🤝 Community
-   [Contributing](./CONTRIBUTING.md)
-   [Code of Conduct](./CODE_OF_CONDUCT.md)
-   [Security Policy](./SECURITY.md)
-   [Support](./SUPPORT.md)

---
*Countering entropy, one VisionParticle at a time.*
