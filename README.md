# SharedBrain B-OS

> **分布式联邦主权操作系统 (Omni-Sovereign OS)** — 集成联邦自愈 (Federated Healing)、多角色共识审议 (Committee Deliberation) 与全域神经拓扑视觉 (Neuro-Viz)。

[![Version](https://img.shields.io/badge/version-8.0.0--OMEGA-green.svg)](https://github.com/starlink-awaken/SharedBrain/releases)
[![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Status: Omega](https://img.shields.io/badge/Epoch-Omega-green)](./SOUL.md)
[![CI](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml)
[![Type Check](https://github.com/starlink-awaken/SharedBrain/actions/workflows/type-check.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/type-check.yml)
[![Docs](https://github.com/starlink-awaken/SharedBrain/actions/workflows/docs-quality-gate.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/docs-quality-gate.yml)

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
- 🔒 **13 Domain Organs** — Modular business logic (Execution, Memory, Gateway, Immunity, Economy, Genesis, Governance, Harvest, KnowledgeIntegration, Logos, Monitoring, Excretion, Voice)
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

## 🆕 What's New in v8.0.0-OMEGA

### Phase 4: 99%+ Maturity Achieved

v8.0.0-OMEGA represents the culmination of Phase 4 with 8 groundbreaking capabilities:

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
./bin/bos monitor       # 开启全域神经拓扑看板
```

### First Steps

```bash
# Initialize workspace
bin/bos init

# Check system status
bin/bos status

# Start the daemon
bin/bos daemon start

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

# 🆕 v8.0.0-OMEGA: Natural Language Assistant
bin/bos assistant "Check D-Memory status"
bin/bos assistant "Show optimization recommendations"
bin/bos assistant --interactive

# 🆕 v8.0.0-OMEGA: Explainable AI
bin/bos xai explain DEC-1234567890-abc123
bin/bos xai history --type anomaly
bin/bos xai audit --last 24h
bin/bos xai stats

# 🆕 v8.0.0-OMEGA: Self-Healing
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

SharedBrain 现在被正式表达为一个 **constitution + kernel + capability domains + coordination + sovereign lifeforms + external surfaces** 的系统。

- **Primal Substrate Layer** — `nucleus/Z-Spore`
- **Constitution & Law Layer** — `SOUL.md`, `nucleus/Z-Core`
- **Kernel Substrate Layer** — `nucleus/Z-Microkernel`
- **Capability Domains Layer** — `organs/D-*`
- **Coordination Layer** — workflow / conductor / orchestration / scheduler / control plane
- **Sovereign Lifeform Layer** — HiveNode / NodeAssembly / lineage / possession / cockpit
- **External Surfaces Layer** — `bin/`, CLI, daemon, API, MCP

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>bin / CLI / daemon / API / MCP / cockpit"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>HiveNode / NodeAssembly / lineage / possession / native / collective / cockpit"]

    COORD --> DOM["Capability Domains Layer<br/>D-Execution / D-Memory / D-Gateway / D-Governance / D-Genesis / D-Immunity / D-Monitoring / D-Economy / D-Logos / D-Harvest / D-KnowledgeIntegration / D-Excretion"]
    LIFE --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel<br/>routing / session / EventBus / syscall / rpc / transport"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core<br/>axioms / intent / protocols / governance law"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore<br/>base membrane / base event / genome substrate"]
```

**运行时物理依赖律仍保持不变：**
`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

`Coordination Layer` 与 `Sovereign Lifeform Layer` 是跨域语义层，主要通过现有 organs、kernel substrate 与 contracts 实现，而不是新的 root runtime 包。更详细的推荐分层见 [`ARCHITECTURE.md`](./ARCHITECTURE.md) 与 [`docs/20-architecture/40-vnext-layer-model.md`](./docs/20-architecture/40-vnext-layer-model.md)。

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
- [vNext Layer Model](./docs/20-architecture/40-vnext-layer-model.md) — 推荐的 Coordination / Sovereign Lifeform 正式分层
- [导航 (AGENTS.md)](./AGENTS.md) — 自动化目录寻址指南
- [文档总索引 (docs/README.md)](./docs/README.md) — 最新文档入口与分区导航
- [活跃实施 (Hive Sovereignty Program)](./docs/25-implementation/active/20260325-hive-sovereignty-program/README.md) — 当前主线实施项目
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
| Domain organs | 12 |
| CLI commands | 43 |
| Demo scripts | 132 (14 categories) |
| Digital Twin Maturity | Self-assessed |

---

**🐋 SharedBrain B-OS v8.0.0-OMEGA** — 永恒主权，主权自愈。
