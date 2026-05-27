---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Summary: Extended onboarding guide for developers and operators starting with SharedBrain B-OS.
---

## 0. 形式化摘要 ≝

```logic
Document(GettingStarted) :
    Define(Goal)    : 帮助新开发者理解安装、架构与首次交互路径
    Define(Scope)   : 环境准备、架构入门、CLI / daemon 基础理解
□ (Onboarding_Clear ↔ Reader_can_install_and_navigate_the_system_safely)
Constraint: "[!!] Prefer verified bootstrap paths over aspirational workflows"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户不只想“跑通”，而是想理解系统整体结构与进入路径时，优先使用本页。
>
> **使用时机**:
> 1. 新开发者需要更完整的入门路径时
> 2. README quick start 之后需要进一步解释时
>
> **禁止行为**:
> - 不要把本页当成生产部署手册；部署请转到 `docs/03-operations/README.md`



# Getting Started with SharedBrain B-OS

> **Time to first command**: ~15 minutes  
> **Version**: 5.5.0  
> **Audience**: New developers and operators

SharedBrain B-OS is a self-sustaining Digital Lifeform OS built on a 7-Chakra Microkernel
Fractal Architecture. Unlike a typical application, B-OS is a persistent daemon with a CLI
front-end, a BOS-URI routing layer, and autonomous organ subsystems. This guide gets you
running in three steps.
## Installation (3 minutes)

### 1. Clone the repository

```bash
git clone <your-sharedbrain-remote-url>
cd SharedBrain
```

### 2. Install dependencies

```bash
# Core runtime — required for the daemon and CLI
pip install -r requirements/core.txt

# Development tools — linting, testing, type-checking
pip install -r requirements/dev.txt

# Memory/NLP subsystem — vector search, embeddings (optional but recommended)
pip install -r requirements/memory.txt
```

> **Tip**: Use a virtual environment to keep your global Python clean:
> ```bash
> python3.13 -m venv .venv && source .venv/bin/activate
> ```

### Repository boundary note

At the repository root you will also see hidden directories such as `.agent/`, `.claude/`,
`.gemini/`, `.kiro/`, `.omc/`, `.serena/`, `.sisyphus/`, and `.plan/`. These are local or
external agent workflow/configuration directories, not core B-OS runtime modules. Treat them
as tool state unless a canonical document explicitly tells you to interact with one.

### 3. Verify the installation

```bash
python3 -c "import fastapi, psutil, yaml; print('✅ Core deps OK')"
```
## Understanding the Architecture (5 minutes)

B-OS is built around **five plain ideas**:

### 1. The Genome (`nucleus/Z-Spore/`)
The immutable source of truth. Think of it as the system's DNA — it stores archetypes
(blueprints for workers and tools), core axioms, and the primordial engine. Nothing in
Z-Spore is ever modified at runtime.

### 2. The Brain-stem (`nucleus/Z-Core/`)
Holds the constitution (governance laws, layer hierarchy L0–L4) and long-term memory
pointers. It answers: *"What rules must I never break?"*
> **Note:** The full layer model (L0–L4) is documented in the Architecture section. The [Extended FAQ](../04-faq/extended-faq.md) uses a simplified L0–L2 view for clarity; both describe the same system.

### 3. The Microkernel (`nucleus/Z_Microkernel/`)
A minimal dispatcher. Every request — whether from the CLI or another node — arrives as a
`bos://domain/resource/action` URI. The microkernel routes it to the right organ without
knowing the organ's internals.

### 4. The Organs (`organs/D-*/`)
The system has **7 core Domain Organs** (listed below). The full system includes additional organs for specialized functions; see the [FAQ](../04-faq/faq.md) for the complete list of 12 Domain Organs.

| Organ | Role |
|---|---|
| `D-Execution` | Runs AI workers, dispatches tools, Symphony Protocol |
| `D-Economy` | EU energy ledger, Nectar reward tracking |
| `D-Memory` | Vector search, FactGraph, semantic knowledge |
| `D-Immunity` | Security audits, sandbox isolation |
| `D-Genesis` | System bootstrapping, archetype evolution |
| `D-Excretion` | History archiving, garbage collection |
| `D-Gateway` | P2P node discovery, cross-node routing |

### 5. The Synapse Bus (`organs/synapse_hub.py`)
How organs talk to each other. Messages flow through a publish/subscribe bus — no organ
imports another organ directly. This keeps the system decoupled and replaceable.

### Architecture diagram

```
┌─────────────────────────────────────────────────────┐
│                    CLI  /  MCP  /  HTTP              │  ← You are here
└──────────────────────┬──────────────────────────────┘
                       │  bos://uri
┌──────────────────────▼──────────────────────────────┐
│               Z-Microkernel  (router)                │
│         syscall gateway · cognitive bus              │
└──┬──────────┬──────────┬──────────┬─────────────────┘
   │          │          │          │
   ▼          ▼          ▼          ▼
D-Exec    D-Memory   D-Economy  D-Immunity  … (7 organs)
   │          │
   ▼          ▼
Z-Spore/archetypes   Z-Core/L0-Genome
  (workers, tools)     (laws, axioms)
```
## Environment Variables

Set these before starting the daemon to customise behaviour:

| Variable | Default | Description |
|---|---|---|
| `BOS_ROOT` | current dir | Absolute path to the SharedBrain repo |
| `BOS_DAEMON_URL` | `http://127.0.0.1:7420` | URL where the daemon listens |
| `BOS_CLUSTER_KEY` | *(none)* | **Required in production** — authentication key |
| `BOS_AGENT_ID` | `UNKNOWN` | Identifies this node in the swarm |
| `BOS_DEBUG` | *(unset)* | Set to `1` for verbose stack traces |
| `BOS_LOG_LEVEL` | `INFO` | Log verbosity (`DEBUG`, `INFO`, `WARNING`) |

Quick setup example:

```bash
export BOS_ROOT="$(pwd)"
export BOS_AGENT_ID="my-laptop-node"
export BOS_LOG_LEVEL="DEBUG"
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```
## Troubleshooting Quick Reference

| Symptom | Likely cause | Fix |
|---|---|---|
| `Could not connect to B-OS Daemon` | Daemon not running | Run `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420` |
| `ModuleNotFoundError` | Missing deps | `pip install -r requirements/core.txt` |
| `BOS_CLUSTER_KEY must be set` | Missing env var | Set `BOS_CLUSTER_KEY` before starting |
| Daemon starts then crashes | Port 7420 in use | `lsof -i :7420` then kill the conflicting process |
| `Permission denied` on `bin/bos` | Not executable | `chmod +x bin/bos` |

See the [Extended FAQ](../04-faq/extended-faq.md) for more troubleshooting topics.
