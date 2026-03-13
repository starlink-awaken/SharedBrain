---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Getting Started with SharedBrain B-OS

> **Time to first command**: ~15 minutes  
> **Version**: 5.4.1  
> **Audience**: New developers and operators

SharedBrain B-OS is a self-sustaining Digital Lifeform OS built on a 7-Chakra Microkernel
Fractal Architecture. Unlike a typical application, B-OS is a persistent daemon with a CLI
front-end, a BOS-URI routing layer, and autonomous organ subsystems. This guide gets you
running in three steps.

---

## Prerequisites (2 minutes)

| Requirement | Minimum | Recommended |
|---|---|---|
| Python | 3.13 | 3.13.x |
| RAM | 4 GB | 8 GB |
| Disk | 2 GB free | 10 GB free |
| OS | macOS / Linux | macOS 14+ / Ubuntu 22.04+ |

**Optional but useful:**

- [Ollama](https://ollama.ai) — for local LLM support (D-Memory semantic search)
- Docker — for containerised deployment
- `rich` Python library (installed automatically with core deps)

Check your Python version:

```bash
python3 --version
# Expected: Python 3.13.x
```

---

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
as tool state unless a canonical document explicitly tells you to interact with one. For the
full whitelist and boundary rules, see [`08-repository-boundaries.md`](./08-repository-boundaries.md).

### 3. Verify the installation

```bash
python3 -c "import fastapi, psutil, yaml; print('✅ Core deps OK')"
```

---

## Your First Commands (5 minutes)

B-OS has two paths you interact with:

1. **Offline CLI** (`bin/bos`) — gives you init, status, and health checks without a daemon
2. **The Daemon** (`bos_daemon`) — optional for RPC-backed workflows such as `task`, `call`, and `swarm`

### Step 1 — Prove the CLI works locally

```bash
bin/bos init
bin/bos status
bin/bos health --verbose
```

Expected outcome:
- the onboarding wizard completes
- `bin/bos status` renders the offline dashboard
- `bin/bos health --verbose` reports local readiness and whether the daemon is reachable

### Step 2 — Start the daemon

Open a **dedicated terminal** and keep it running:

```bash
PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" \
uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420
```

You'll see the daemon register itself and start listening on `http://127.0.0.1:7420`.

### Step 3 — Check daemon-backed workflows (new terminal)

```bash
bin/bos task list
```

Expected output (abbreviated):

```
No tasks recorded yet.
```

### Step 4 — Submit your first intent

```bash
# Quick inline intent
bin/bos task submit --intent "Summarise the last 3 git commits in this repo"

# Or from a YAML file (for complex intents)
bin/bos task submit --file examples/intent_sample.yaml
```

### Step 5 — Watch the live dashboard

```bash
bin/bos dashboard
# Press Ctrl+C to exit
```

### Step 6 — Query the memory graph

```bash
bin/bos memory query "SharedBrain" --depth 2
```

---

## Understanding the Architecture (5 minutes)

B-OS is built around **five plain ideas**:

### 1. The Genome (`nucleus/Z-Spore/`)
The immutable source of truth. Think of it as the system's DNA — it stores archetypes
(blueprints for workers and tools), core axioms, and the primordial engine. Nothing in
Z-Spore is ever modified at runtime.

### 2. The Brain-stem (`nucleus/Z-Core/`)
Holds the constitution (governance laws, layer hierarchy L0–L4) and long-term memory
pointers. It answers: *"What rules must I never break?"*

### 3. The Microkernel (`nucleus/Z_Microkernel/`)
A minimal dispatcher. Every request — whether from the CLI or another node — arrives as a
`bos://domain/resource/action` URI. The microkernel routes it to the right organ without
knowing the organ's internals.

### 4. The Organs (`organs/D-*/`)
Seven independent functional domains, each responsible for one area:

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

---

## Common Operations

### Health & monitoring

```bash
# Overall system status
bin/bos status

# Live TUI dashboard (auto-refreshes)
bin/bos dashboard

# Check active workers in the local swarm
bin/bos swarm radar

# List discovered remote P2P nodes
bin/bos swarm nodes
```

### Task management

```bash
# Submit a text intent
bin/bos task submit --intent "Your goal here"

# Submit a YAML intent file
bin/bos task submit --file path/to/intent.yaml

# List all running/recent tasks
bin/bos task list

# Get status of a specific task
bin/bos task status <task-id>
```

### BOS-URI direct calls

```bash
# Query the economy ledger balance
bin/bos call bos://economy/ledger/balance

# Get execution system status
bin/bos call bos://execution/status

# Pass JSON payload
bin/bos call bos://memory/fact_graph/query --payload '{"entity": "SharedBrain"}'
```

### Memory & knowledge

```bash
# Query the FactGraph for an entity
bin/bos memory query "D-Execution"

# Deeper traversal (depth 2)
bin/bos memory query "@Prime" --depth 2
```

### Soul / Role management

```bash
# Load an agent role from a soul file
bin/bos possess nucleus/Z-Spore/archetypes/workers/cli_agents.yaml
```

---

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

---

## Next Steps

Once you're comfortable with the basics, explore these guides:

| Guide | What you'll learn |
|---|---|
| [CLI_GUIDE.md](./CLI_GUIDE.md) | Full CLI reference — every command, flag, and example |
| [ARCHITECTURE_SIMPLIFIED.md](./ARCHITECTURE_SIMPLIFIED.md) | Plain-English deep-dive into each layer |
| [Deployment Guide](../40-operations/42-deployment-guide.md) | Production deployment, config, health checks |
| [20-architecture/21-b-os-architecture.md](./20-architecture/21-b-os-architecture.md) | Full architectural spec |
| [SOUL.md](../SOUL.md) | The system constitution — read this before making any architectural changes |
| [00-overview/03-contributing.md](./00-overview/03-contributing.md) | How to contribute code, RFCs, and archetypes |

---

## Troubleshooting Quick Reference

| Symptom | Likely cause | Fix |
|---|---|---|
| `Could not connect to B-OS Daemon` | Daemon not running | Run `PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420` |
| `ModuleNotFoundError` | Missing deps | `pip install -r requirements/core.txt` |
| `BOS_CLUSTER_KEY must be set` | Missing env var | Set `BOS_CLUSTER_KEY` before starting |
| Daemon starts then crashes | Port 7420 in use | `lsof -i :7420` then kill the conflicting process |
| `Permission denied` on `bin/bos` | Not executable | `chmod +x bin/bos` |

See the [Deployment Guide](../40-operations/42-deployment-guide.md) for a full troubleshooting section.
