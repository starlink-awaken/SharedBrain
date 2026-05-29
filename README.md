---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS (Biological OS) v10.0.0

## 🧬 Overview
SharedBrain B-OS is the **trusted runtime control plane** inside the Workspace / DigitalBrainOS family umbrella: the **workspace ecosystem control plane**, governed runtime kernel, operator console, and evidence-carrying control plane that coordinates adjacent substrates and services across the broader family. In this phase, the primary flagship surface is the **Agent OS Runtime Console**.

More specifically, SharedBrain is the **family-aware runtime console**: the governed runtime stage where one-way-in family intent becomes routed work, inspectable evidence, and durable result-home outcomes. Sibling projects such as KOS, Agora, gateway, agentmesh, MetaOS, eCOS, Forge, and bos-skill-cli therefore remain external capability systems that SharedBrain integrates and governs rather than absorbs.

SharedBrain is also the **operator home** of the family: the durable place where routed work, inspectable evidence, remembered context, and result-home objects converge after execution.

SharedBrain now hosts the **flagship research journey** of the family: the first family-complete scenario after the **runtime-home activation chain**. Users still enter through `bin/bos init -> bin/bos doctor -> bin/bos daemon start -> bin/bos task submit`, but the flagship scenario is where research becomes evidence, knowledge-sink updates, and a durable result-home.

## 🏗️ Core Architecture
The default runtime architecture is a governed control-plane stack enforced by the
**Z-Microkernel**:

-   **Runtime core**: `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`
-   **Physical dependency law**: `organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore`
-   **Growth surfaces**: MCP / plugin / federation remain explicit extension planes rather than bundled runtime-core requirements
-   **Result-home loop**: task submission, approvals, results, pulse, and memory converge in one operator home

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

Canonical runtime-home anchor: `bin/bos init` -> `bin/bos doctor` -> `bin/bos daemon start` -> `bin/bos task submit --intent "<goal>"` -> `bin/bos results show <task_id>` -> `bin/bos pulse --follow`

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
