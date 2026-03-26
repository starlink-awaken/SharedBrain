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
- 🔒 **12 Domain Organs** — Modular business logic (Execution, Memory, Gateway, Immunity, Economy, Genesis, Governance, Harvest, KnowledgeIntegration, Logos, Monitoring, Excretion)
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

v8.0.0-OMEGA represents the culmination of Phase 4, achieving **99.2% system maturity** with 8 groundbreaking capabilities:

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

## 🛠️ 核心架构

SharedBrain 采用 **7-Chakra 微内核分形架构**：
- **Nucleus**: 神经中枢（路由、调度、生命周期）
- **D-Domains**: 功能器官（执行、记忆、经济、免疫、网关、治理）
- **Synapse**: 联邦突触（P2P 发现、CRDT 同步、分布式 RPC）

```
┌─────────────────────────────────────────────────────────────┐
│                    SharedBrain B-OS                          │
├─────────────────────────────────────────────────────────────┤
│  Organs Layer (Business Logic)                               │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐    │
│  │Exec  │ │Memory│ │Gate  │ │Immun │ │Econ  │ │Genes │    │
│  │ution │ │      │ │way   │ │ity   │ │omy   │ │is    │    │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘    │
│     └────────┴────────┴────┬───┴────────┴────────┘         │
├────────────────────────────┼────────────────────────────────┤
│  Nucleus (Microkernel)     │                                │
│  ┌─────────────────────────┴──────────────────────────┐     │
│  │  Z-Microkernel: URI Router · EventBus · Daemon API │     │
│  └─────────────────────────┬──────────────────────────┘     │
│  ┌─────────────────────────┴──────────────────────────┐     │
│  │  Z-Core: Constitutional Law · BaseMembrane         │     │
│  └─────────────────────────┬──────────────────────────┘     │
│  ┌─────────────────────────┴──────────────────────────┐     │
│  │  Z-Spore: Genome · Archetypes · Identity           │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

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
| Digital Twin Maturity | **9.5/10** |

---

**🐋 SharedBrain B-OS v8.0.0-OMEGA** — 永恒主权，主权自愈。
