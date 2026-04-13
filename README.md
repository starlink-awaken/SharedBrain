# SharedBrain B-OS

> **分布式联邦主权操作系统 (Omni-Sovereign OS)** — 集成联邦自愈 (Federated Healing)、多角色共识审议 (Committee Deliberation) 与全域神经拓扑视觉 (Neuro-Viz)。

[![Version](https://img.shields.io/badge/version-10.0.0-green.svg)](https://github.com/starlink-awaken/SharedBrain/releases)
[![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Omega](https://img.shields.io/badge/Epoch-Omega-green)](./SOUL.md)
[![CI](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml)
[![Type Check](https://github.com/starlink-awaken/SharedBrain/actions/workflows/type-check.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/type-check.yml)
[![Docs](https://github.com/starlink-awaken/SharedBrain/actions/workflows/docs-quality-gate.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/docs-quality-gate.yml)

---

## ⚡ Quick Start: Proof of Life (Zeta+3)
To empirically verify the system's core "Evolution" and "Swarm" capabilities, run:

```bash
export PYTHONPATH=$PYTHONPATH:.
python3 bin/ops/clean_boot.py
python3 demos/reproduce_zeta_3.py
```

**Verifies:** Metabolic Evolution, Swarm Gossip & Trust, and Nectar Settlement.

---

## 📖 Table of Contents

- [Features](#-features)
- [Epoch Omega 特性](#-epoch-omega-特性)
- [Architecture](#️-核心架构)
- [Quick Start](#-quick-start)
- [Installation](#installation)
- [Docker](#-docker)
- [Development](#️-development)
- [Documentation](#-认知导引)
- [Contributing](./CONTRIBUTING.md)
- [License](./LICENSE)

## ✨ Features

- 🧬 **Constitutional AI** — SOUL.md governance with immutable axioms and sovereign commitments
- 🔒 **17 Domain Organs** — Modular business logic (Execution, Memory, Gateway, Immunity, Economy, Genesis, Governance, Harvest, KnowledgeIntegration, Logos, Monitoring, Excretion, Voice, Extension, Intelligence, Harness, Cloud)
- ⚡ **URI-based Routing** — `bos://` protocol for unified resource addressing
- 🛡️ **Immune System** — Self-healing & federated defense with cross-node patch broadcast
- 📊 **Full Observability** — Real-time neuro-topology dashboard, tracing, metrics, and events
- 🤖 **Multi-Agent Consensus** — Committee deliberation driven by `@Builder`, `@Devil`, `@Sage`
- 🌾 **Knowledge Harvesting** — D-Harvest for automated web content extraction and knowledge graph building
- 🔄 **Knowledge Pipeline** — D-Harvest → D-KnowledgeIntegration → D-Execution closed-loop system
- 💻 **100% CLI Coverage** — 43 top-level commands covering all domain organs and BOS URI endpoints
- 🔗 **Cross-Context Association Engine** — TRK-030: cross-domain knowledge linking
- ⚙️ **Physical Resource Enforcement** — TRK-031: real resource limits (not annotation-only)
- ✅ **E2E Full-Chain Validation** — 58/58 steps verified end-to-end
- 🎬 **Streamlined Demo Suite** — 14 categories, 132 scripts, ~12s execution

### Capability Maturity Snapshot

SharedBrain should be read as a **runtime-first constitutional swarm OS**: the CLI → daemon/control plane → `bos://` routing → execution/swarm/workers chain is the current operational center of gravity. Broader surfaces exist at mixed maturity and should not be read as equivalent to the runtime core.

| Capability slice | Maturity | Current framing |
|---|---|---|
| CLI | **core** | Primary operator surface with broad command coverage |
| Daemon / control plane | **core** | Stable runtime entrypoint for orchestration, lifecycle, and supervision |
| BOS URI routing | **core** | Canonical addressing and cross-domain invocation model |
| Execution / swarm / workers | **core** | Main execution substrate for workflows, agents, and distributed work |
| Federation / mesh / gateway | **mature** | Strong multi-node routing and gateway posture, but broader mesh ambitions remain progressive |
| Memory / knowledge / harvest | **mature** | Persistent memory and knowledge pipeline are real platform capabilities |
| Economy / resource governance | **mature** | EU/resource controls are part of the operating model, not a UI-only concept |
| Immunity / security / audit | **mature** | Self-healing, quarantine, and audit/security controls are established system functions |
| Governance / approvals | **usable-but-narrow** | Constitutional and approval mechanisms are present, but concentrated in defined governance paths |
| Observability / dashboard | **usable-but-narrow** | Monitoring is operational; richer dashboard and topology surfaces are narrower than core runtime paths |
| Continuity / session | **emerging** | Continuity, sync, migration, and recovery are active system seams, not yet equal to core runtime maturity |
| Extensions / plugins / MCP | **emerging** | Important extensibility direction with real hooks, still uneven across ecosystem depth |
| Frontend / demos / experimental surfaces | **experimental** | Demo, dashboard-adjacent, and other experiential surfaces are intentionally not equivalent to runtime-core maturity |

### v10.0.0 Advanced Features

- 🧠 **Semantic Caching** — Embedding-based similarity matching for intelligent intent caching
- 🔐 **State Encryption** — AES-256 encryption for sensitive state metadata at rest
- 🌐 **Distributed State** — Leader-Follower replication with event sourcing for consistency
- ⚡ **High Performance** — Connection pooling with 50x improvement (0.01ms transitions)

## 🆕 What's New in v10.0.0 — Next Generation

### Semantic AI, Encryption & Distributed State

v10.0.0 delivers enterprise-grade infrastructure for semantic understanding, data security, and distributed consistency.

- 🧠 **SemanticCacheV2** — Embedding-based semantic similarity for intelligent caching
- 🔐 **EncryptedStateMgmt** — AES-256 encryption for sensitive metadata at rest (`generate_encryption_key()` direct-key mode, or password mode + `BOS_STATEMGMT_SALT`)
- 🌐 **DistributedStateMgmt** — Leader-Follower replication for multi-node consistency
- ⚡ **Connection Pooling** — 50x performance improvement with persistent SQLite/HTTP connections
- 📊 **Prometheus Metrics** — Built-in metrics collection for observability

## 📚 Historical Milestone — v8.0.0-OMEGA

### Phase 4: 99%+ Maturity Achieved

Historical milestone: v8.0.0-OMEGA represented the culmination of Phase 4 with 8 groundbreaking capabilities:

- 🤖 **LLM Intelligent Assistant** — Natural language interface (`bos assistant "query"`)
- 🔐 **Quantum-Safe Cryptography** — Post-quantum security with ML-KEM-768 and SLH-DSA
- 🔍 **XAI Framework** — 100% decision transparency with SHAP-like analysis (`bos xai explain`)
- 🛠️ **Self-Healing Engine** — 90% auto-recovery rate with intelligent diagnosis (`bos heal run`)
- 📡 **Edge Computing** — Deploy to edge nodes with 256MB footprint
- 🌐 **Federated Learning** — Privacy-preserving distributed AI with DP-SGD
- 🔒 **Privacy Vault** — Zero data leakage with homomorphic computation
- ⚖️ **Ethical AI Governance** — Automated fairness, transparency, and value alignment

## 🌌 Epoch Omega 特性

- **联邦自愈 (Distributed Immunity)**: 跨节点故障模式感知与补丁广播，单点创伤即全网免疫。
- **主权审议 (Sovereign Deliberation)**: 由 `@Builder`, `@Devil`, `@Sage` 驱动的跨节点 RFC 审议机制。
- **神经拓扑 (Neuro-Viz Dashboard)**: 实时渲染联邦节点间的交互脉冲与能量流向。
- **联邦经济 (AMM Economy)**: 基于自动做市商算法的跨节点资源（EU）自动定价与分配。

## 🚀 Quick Start

### Prerequisites

- Python ≥ 3.13
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Verify installation
bin/bos doctor
bin/bos version
```

### 快速开始

```bash
./bin/bos init          # 初始化本地生命种子
./bin/bos daemon start  # 启动 B-OS 联邦守护进程
./bin/bos pulse --follow  # 开启实时脉冲流观测
./bin/bos dashboard     # 打开实时运维看板
```

`bos pulse --follow` is the canonical live observability surface, `bos monitor`
remains as a compatibility alias, and `bos dashboard` is the full-screen control center.

### First Steps

```bash
# Initialize workspace
bin/bos init

# Check system status
bin/bos status

# Start the daemon
bin/bos daemon start

# Follow the live pulse stream
bin/bos pulse --follow

# View available tutorials
bin/bos learn --list

# Economy system
bin/bos economy balance
bin/bos economy market --json

# Gateway system
bin/bos gateway p2p status
bin/bos gateway federation route node_789 --envelope "msg"

# Immunity system
bin/bos immunity status
bin/bos immunity quarantine agent_123 --reason "Suspicious"

# Historical milestone (v8.0.0-OMEGA): Natural Language Assistant
bin/bos assistant "Check D-Memory status"
bin/bos assistant "Show optimization recommendations"
bin/bos assistant --interactive

# Historical milestone (v8.0.0-OMEGA): Explainable AI
bin/bos xai explain DEC-1234567890-abc123
bin/bos xai history --type anomaly
bin/bos xai audit --last 24h
bin/bos xai stats

# Historical milestone (v8.0.0-OMEGA): Self-Healing
bin/bos heal status
bin/bos heal run --dry-run
bin/bos heal history
bin/bos heal config --auto-heal on
```

### 🐳 Docker

```bash
# Build and run with Docker
docker build -f deployment/Dockerfile -t sharedbrain:latest .
docker compose up -d

# Verify
curl http://localhost:7420/health
```

## 🆕 P5–P8: Digital Twin Evolution (2026-03-27)

### P5 — Digital Twin Core Loop
- **Tool bundle** — structured tool registry with sandboxed execution (bos://gateway/mcp/*)
- **Personal memory** — FactGraph + HoloMemory persistent store with episodic/semantic layers
- **User control** — ApprovalQueue + UserVeto + EmergencyStop sovereignty mechanisms

### P6 — Voice I/O, Multi-Device Sync & Web Dashboard
- **Voice I/O** — voice input/output pipeline (STT/TTS)
- **Multi-device sync** — session sync with real CRDT (VectorClock, LWWRegister, ORSet)
- **Web dashboard** — real-time FastAPI + WebSocket dashboard (bin/bos_web_dashboard.py)

### P7 — Self-Evolution & Safety Controls
- **Self-evolution loop** — PatternMiner → HabitLearner → CrystallizationGate autonomous learning
- **Safety controls** — EmergencyStop, RiskClassifier, EthicalGovernance

### P8 — Federated Ecosystem
- **Family hive** — FamilyHiveNetwork + CrossTwinMemory with FactGraph persistence
- **Digital legacy** — LegacyKeeper for long-term identity continuity
- **Collective mind** — shared reasoning across agent instances

→ See [CHANGELOG.md](./CHANGELOG.md) for full details.

## 🛠️ 核心架构

SharedBrain 现在被正式表达为一个 **constitutional swarm operating system**，具有稳定的物理 runtime stack、明确命名的 semantic overlays，以及由 **Project HIVE-CONTINUUM / 蜂巢连续体计划** 定义的 wave-2 seams。

稳定 stack：

- **Primal Substrate Layer** — `nucleus/Z-Spore`
- **Constitution & Law Layer** — `SOUL.md`, `nucleus/Z-Core`
- **Kernel Substrate Layer** — `nucleus/Z-Microkernel`
- **Capability Domains Layer** — `organs/D-*`
- **Coordination Layer** — workflow / conductor / orchestration / scheduler / control plane
- **Sovereign Lifeform Layer** — HiveNode / NodeAssembly / lineage / possession / cockpit
- **External Surfaces Layer** — `bin/`, CLI, daemon, API, MCP, dashboard, cockpit

wave-2 seams：

- **Multimodal Surface Mesh** — `D-Voice`, dashboard, voice/MCP ingress
- **Continuity Plane** — session persistence, sync, migration, conflict convergence
- **Federation & Collective Cognition Plane** — family hive, delegation, deliberation, federated cognition
- **Legacy Continuity Subplane** — export, transfer, archive, restore

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>CLI / daemon / API / MCP / dashboard / cockpit / voice"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>node / hive / lineage / possession / cockpit / assembly"]

    SURF -.multimodal.-> MM["Multimodal Surface Mesh<br/>D-Voice / dashboard / MCP ingress"]
    COORD -.continuity.-> CONT["Continuity Plane<br/>session / sync / migration / conflict convergence"]
    LIFE -.federation.-> FED["Federation & Collective Cognition Plane<br/>family hive / deliberation / federated cognition"]
    LIFE -.legacy.-> LEG["Legacy Continuity Subplane<br/>export / transfer / archive / restore"]

    COORD --> DOM["Capability Domains Layer<br/>D-* organs"]
    LIFE --> DOM
    MM --> DOM
    CONT --> DOM
    FED --> DOM
    LEG --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel<br/>routing / session / EventBus / syscall / rpc / transport"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core<br/>axioms / intent / protocols / governance law"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore<br/>base membrane / base event / genome substrate"]
```

**运行时物理依赖律仍保持不变：**
`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

`Coordination Layer`、`Sovereign Lifeform Layer` 与 `HIVE-CONTINUUM` seams 都是跨域语义组织面，不是新的 root runtime 包。当前 active implementation frame 以 `docs/99-internal/05-wip/active/` 承载任务、门禁与当前 implementation slice；`docs/25-implementation/active/20260325-hive-sovereignty-program/` 仅保留为 legacy compatibility packet。更详细的推荐分层见 [`ARCHITECTURE.md`](./ARCHITECTURE.md)、[`docs/20-architecture/40-vnext-layer-model.md`](./docs/20-architecture/40-vnext-layer-model.md) 与 [`docs/20-architecture/41-hive-continuum-contract-map.md`](./docs/20-architecture/41-hive-continuum-contract-map.md)。

## 🔧 Development

```bash
# Install dev dependencies
make install-dev

# Run tests
make test

# Lint + type check
make check

# Format code
make format
```

## 📚 认知导引

- [宪法 (SOUL.md)](./SOUL.md) — 核心公理与主权承诺
- [架构 (ARCHITECTURE.md)](./ARCHITECTURE.md) — 深度技术实现
- [🤖 AI Agent 专属入口 (AGENTS/)](./AGENTS/) — **如果您是 AI Agent，从这里开始**
- [vNext Layer Model](./docs/20-architecture/40-vnext-layer-model.md) — 推荐的 HIVE-CONTINUUM 正式分层
- [HIVE-CONTINUUM Contract Map](./docs/20-architecture/41-hive-continuum-contract-map.md) — Multimodal / Continuity / Federation / Legacy 的 truth/ownership 路由
- [导航 (AGENTS.md)](./AGENTS.md) — 自动化目录寻址指南
- [文档总索引 (docs/README.md)](./docs/README.md) — 最新文档入口与分区导航
- [活跃实施 (Hive Sovereignty Program / HIVE-CONTINUUM)](./docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md) — 当前主线实施项目
- [研究与分析 (docs/15-research/README.md)](./docs/15-research/README.md) — 研究、评估与技术审计
- [贡献 (CONTRIBUTING.md)](./CONTRIBUTING.md) — 如何参与项目开发
- [安全 (SECURITY.md)](./SECURITY.md) — 安全策略与漏洞上报
- [行为准则 (CODE_OF_CONDUCT.md)](./CODE_OF_CONDUCT.md) — 社区行为规范
- [支持 (SUPPORT.md)](./SUPPORT.md) — 获取帮助与提交问题

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| Python code | 550,000+ lines |
| Tests | 13,248+ across 900+ files |
| Domain organs | 13 |
| CLI commands | 43 |
| Demo scripts | 132 (14 categories) |
| Digital Twin Maturity | Self-assessed |

---

**🐋 Historical Milestone — SharedBrain B-OS v8.0.0-OMEGA** — 永恒主权，主权自愈。
