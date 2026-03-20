---
title: SharedBrain B-OS
description: Omni-Sovereign Digital Organism Operating System
---

# SharedBrain B-OS

> 🌌 **Omni-Sovereign Digital Organism Operating System**
>
> A constitutionalized personal AI infrastructure — Digital Life OS

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Epoch Omega](https://img.shields.io/badge/Epoch-Omega-purple.svg)](SOUL.md)
[![CI](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml/badge.svg)](https://github.com/starlink-awaken/SharedBrain/actions/workflows/ci.yml)

## What is SharedBrain?

SharedBrain B-OS is a **multi-domain digital organism operating system** built on constitutional AI principles. It provides a complete infrastructure for personal AI agents with self-healing, governance, and federated capabilities.

## Key Features

- 🧬 **Constitutional AI** — Governed by [SOUL.md](https://github.com/starlink-awaken/SharedBrain/blob/main/SOUL.md) physical laws
- 🔒 **12 Domain Organs** — Modular business logic (Execution, Memory, Gateway, Immunity, Economy, Genesis, Governance, Monitoring, Logos, Harvest, KnowledgeIntegration, Excretion)
- ⚡ **URI-based Routing** — `bos://` protocol for cross-domain communication
- 🛡️ **Immune System** — Self-healing, anomaly detection, auto-recovery
- 📊 **Full Observability** — Distributed tracing, metrics, event streaming
- 🤖 **Multi-Agent Orchestration** — Consensus-driven parallel execution
- 🌐 **Federation** — P2P discovery, cross-node governance, federated AMM

## Quick Start

```bash
# Clone and setup
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Verify installation
./bin/bos doctor

# Start the daemon
python3 bin/bos_daemon.py start

# Check system status
./bin/bos status
```

## Architecture

SharedBrain uses a strict 4-layer architecture:

```
organs/D-*  →  nucleus/Z-Microkernel  →  nucleus/Z-Core  →  nucleus/Z-Spore
(business)        (routing)                 (law)              (genome)
```

For details, see the [Architecture Guide](20-architecture/21-b-os-architecture.md).

## Documentation

| Section | Description |
|---------|-------------|
| [Getting Started](00-overview/05-getting-started.md) | First steps with B-OS |
| [Architecture](20-architecture/21-b-os-architecture.md) | System design deep dive |
| [User Guides](30-user-guides/33-cli-guide.md) | CLI and operator manuals |
| [API Reference](60-api/60-bos-capabilities-catalog.md) | Complete API documentation |
| [Operations](40-operations/42-deployment-guide.md) | Deployment and monitoring |
| [Contributing](00-overview/03-contributing.md) | How to contribute |
