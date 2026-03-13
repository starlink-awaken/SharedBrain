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



# Architecture Guide (Plain English)

> **Audience**: New developers who need to understand *why* the system is structured the way
> it is, without wading through formal logic notation.
> For the full formal specification see [`SOUL.md`](../SOUL.md) and
> [`docs/20-architecture/21-b-os-architecture.md`](./20-architecture/21-b-os-architecture.md).

---

## The 5 Core Concepts You Need to Know

### 1. The Microkernel (`nucleus/Z_Microkernel/`)

**What it is**: A thin routing and dispatch layer — the smallest possible core that knows how
to receive a request and forward it to the right place.

**Why it matters**: No business logic lives here. The microkernel only does three things:
parse the incoming `bos://` URI, look up the registered handler, and call it. This means
you can add, swap, or remove any organ without touching the kernel. It is the single
cross-cutting seam the whole system depends on.

**Key files**:
- `nucleus/Z_Microkernel/organs/uri_router.py` — the main URI dispatcher
- `nucleus/Z_Microkernel/mesh/routing.py` — LRU cache + route matching
- `nucleus/Z_Microkernel/organs/synapse_router.py` — pub/sub synapse bus

---

### 2. Organs (`organs/D-*/`)

**What they are**: The seven domain subsystems that do the actual work. Each organ is a
self-contained process (or importable module) that registers its BOS-URI routes with the
microkernel at boot time. Organs never import each other directly — they communicate only
through BOS-URI calls or the synapse bus.

**How they relate to the kernel**: An organ is like a plugin. At startup it announces:
*"I handle all URIs matching `bos://memory/*`."* The microkernel stores that mapping. When a
request arrives for `bos://memory/fact_graph/query`, the microkernel finds and calls the
D-Memory handler — no organ knows about the others.

**The seven organs**:

| Organ | Directory | One-line description |
|---|---|---|
| D-Execution | `organs/D-Execution/` | Orchestrates AI workers; runs the Symphony Protocol |
| D-Economy | `organs/D-Economy/` | EU energy ledger; Nectar reward accounting |
| D-Memory | `organs/D-Memory/` | Vector search, FactGraph, semantic NKS index |
| D-Immunity | `organs/D-Immunity/` | Security sandbox, anomaly detection, threat response |
| D-Genesis | `organs/D-Genesis/` | System bootstrapping and archetype evolution |
| D-Excretion | `organs/D-Excretion/` | Log archiving and data garbage collection |
| D-Gateway | `organs/D-Gateway/` | P2P node discovery and cross-node request routing |

---

### 3. The Synapse Bus (`organs/synapse_hub.py`)

**What it is**: A lightweight publish/subscribe message bus internal to the system.

**How components communicate**: When D-Execution finishes a task, it publishes a
`task.completed` event on the bus. D-Economy subscribes to that event and automatically
updates the EU ledger. D-Memory subscribes and indexes the result. No organ needed to call
the others — the bus delivers the message.

This pattern means adding a new organ that cares about task completion is just:
*subscribe to `task.completed`*.

**Key file**: `organs/synapse_hub.py`
**Cross-machine bus**: `nucleus/Z_Microkernel/organs/synapse_router.py` bridges the local
hub to remote nodes via the D-Gateway.

---

### 4. Roles & Permissions

**The simple model**: B-OS uses a three-layer trust hierarchy.

| Layer | Who | What they can do |
|---|---|---|
| `@Prime` | The system owner | Change any L0 axiom, modify Z-Spore DNA, override any rule |
| `@Worker` | Named agent roles (e.g., `@Sisyphus`, `@Kiro`) | Execute tasks within their EU budget and capability set |
| External | CLI users, MCP clients | Submit intents, query memory, read status — but cannot modify core layers |

**Enforcement**: The D-Immunity organ intercepts every syscall that would modify L0/L1
content. `BaseMembrane` (in `nucleus/Z_Microkernel/organs/sovereign_shield/`) sandbox-wraps
each organ so a misbehaving organ cannot write outside its allowed directories or exceed its
resource quota.

**In practice**: You don't need to configure roles manually for development. Set
`BOS_AGENT_ID` and `BOS_CLUSTER_KEY` environment variables; the system infers trust level
from those values.

---

### 5. The TL Threat Level System

**What it is**: A six-level threat classification used by D-Immunity to decide how to
respond to anomalous or unauthorised actions.

| Level | Name | Meaning | Default Response |
|---|---|---|---|
| TL-0 | Nominal | Normal operation | None |
| TL-1 | Advisory | Minor anomaly detected | Log warning |
| TL-2 | Caution | Policy deviation | Emit alert on synapse bus |
| TL-3 | Elevated | Unauthorised access attempt | Block + quarantine action |
| TL-4 | Critical | Syscall outside allowed scope | Suspend originating worker |
| TL-5 | Lockdown | Active breach / corruption | Halt affected domain; page `@Prime` |

**Key file**: `organs/D-Immunity/` — immune guard + threat classifier.
Threat events are published on the synapse bus with topic `immunity.threat.<level>`.

---

## Directory Structure

```
SharedBrain/
│
├── bos_cli                    # Root entry point: delegates to bin/bos_cli/main.py
├── bin/
│   ├── bos                    # Shell wrapper: python3 -m bin.bos_cli.main "$@"
│   ├── bos_cli/               # CLI implementation (argparse, rich UI, API client)
│   │   ├── main.py            # Command handlers (status, task, memory, swarm…)
│   │   ├── api_client.py      # HTTP client for daemon at BOS_DAEMON_URL
│   │   └── ui.py              # Rich console helpers
├── bos_daemon/
│   └── main.py            # Shim: delegates to kernel infrastructure
│
├── nucleus/
│   ├── Z-Spore/               # IMMUTABLE — DNA, archetypes, primordial engine
│   │   ├── dna/               # Core axioms (R0-ACT-SYS-AX01-*.md)
│   │   ├── archetypes/
│   │   │   ├── workers/       # Worker blueprints (cli_agents.yaml, ide_agents.yaml…)
│   │   │   └── synapses/      # Tool blueprints (core_tools.yaml, gh.yaml…)
│   │   └── engine/            # Primordial bootstrap engine
│   ├── Z-Core/                # Constitution layer (L0 axioms, L1 intent, L2 laws)
│   │   ├── L0-Genome/         # Physical laws — NEVER MODIFY
│   │   ├── L1-Intent/         # Vision and goals
│   │   └── L2-Law/            # Governance standards and RFCs
│   └── Z-Microkernel/         # Runtime kernel
│       ├── gateways/          # Syscall and API gateways
│       ├── organs/            # Cognitive bus and URI router
│       ├── mesh/              # P2P routing and distributed discovery
│       └── infrastructure/    # Core infrastructure services
│           └── bos_daemon/    # FastAPI daemon: /bos/rpc, /bos/session/*, heartbeat

│
├── organs/
│   ├── D-Execution/           # Task orchestration + Symphony Protocol
│   ├── D-Economy/             # EU ledger + Nectar rewards
│   ├── D-Memory/              # FactGraph + NKS vector search
│   ├── D-Immunity/            # Security + sandbox enforcement
│   ├── D-Genesis/             # Bootstrap + archetype evolution
│   ├── D-Excretion/           # Log archiving + GC
│   └── D-Gateway/             # P2P discovery + cross-node relay
│
├── docs/                      # Documentation (you are here)
│   ├── GETTING_STARTED.md
│   ├── CLI_GUIDE.md
│   ├── ARCHITECTURE_SIMPLIFIED.md
│   ├── DEPLOYMENT.md
│   ├── 00-overview/           # Product overview, contributing, roadmap
│   ├── 20-architecture/       # Detailed architecture specs
│   ├── 30-user-guides/        # Operator manuals
│   └── 40-operations/         # Deployment and troubleshooting
│
├── tests/                     # Pytest test suite
├── requirements/
│   ├── core.txt               # Runtime deps
│   ├── dev.txt                # Dev/test/lint deps
│   └── memory.txt             # NLP and vector search deps
└── pyproject.toml             # Project config, ruff, mypy, pytest settings
```

---

## How a Request Flows Through the System

Here is what happens when you run `./bos task submit --intent "Write unit tests"`:

```
Step 1: CLI parses args
  bin/bos_cli/main.py → handle_task_submit()

Step 2: CLI sends HTTP POST to daemon
  POST http://127.0.0.1:7420/call
  Body: { "uri": "bos://execution/intent/digest",
          "payload": { "goal": "Write unit tests" } }

Step 3: Daemon receives request
  nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py → rpc_endpoint()
  Calls Router.call("bos://execution/intent/digest", payload)

Step 4: Microkernel routes the URI
  nucleus/Z-Microkernel/organs/uri_router.py
  Parses URI → domain=execution, resource=intent, action=digest
  Looks up registered handler for bos://execution/intent/*
  → D-Execution organ handler

Step 5: D-Execution orchestrates via Symphony Protocol
  Phase 1 (Anchoring)  → locks goal context
  Phase 2 (Scaffolding) → selects worker(s), allocates EU budget
  Phase 3 (Implementation) → worker(s) execute task
  Phase 4 (Polishing) → self-review, commit to D-Memory

Step 6: Synapse bus events fire
  D-Economy receives "task.started" → charges EU
  D-Memory receives "task.completed" → indexes result
  D-Immunity monitors all phases for anomalies

Step 7: Response returns up the chain
  Daemon → CLI → your terminal
  Output: "✅ Intent accepted! Task ID: task_b8e3a1f2"
```

---

## Key Interfaces

### `BOSUri` — Uniform Resource Identifier
**File**: `nucleus/interfaces/bos_uri.py`
Parses and validates `bos://domain/resource/action` strings. Every cross-component call uses
this format. A `BOSUri` object exposes `.domain`, `.resource`, and `.action` attributes.

### `BaseMembrane` — Organ Sandbox
**File**: `nucleus/Z_Microkernel/organs/sovereign_shield/`
Wraps each organ in an execution boundary. Intercepts filesystem writes and syscalls that
would violate the organ's declared scope. Raises a TL-3 event if a violation is detected.

### `SessionManager` — Agent Session Lifecycle
**File**: `nucleus/Z_Microkernel/engine/session_manager.py`
Creates, retrieves, and destroys agent sessions. Each session holds a loaded `Soul` (role
configuration) and tracks EU consumption for that session's lifetime.

### `SynapseHub` — Event Bus
**File**: `organs/synapse_hub.py`
`publish(topic, payload)` / `subscribe(topic, callback)`. The hub is local-process; the
`SynapseRouter` extends it to remote nodes via D-Gateway websockets.

---

## The Layer Hierarchy (L-2 through L4)

Understanding which layer something lives in tells you how mutable it is:

| Layer | Name | Path | Mutability |
|---|---|---|---|
| L-2 | Origin | (philosophy) | Conceptual only |
| L-1 | Philosophy | (conceptual) | Conceptual only |
| **L0** | **Genome / Axioms** | `nucleus/Z-Core/L0-Genome/` | **IMMUTABLE** — never edit |
| L1 | Vision / Intent | `nucleus/Z-Core/L1-Intent/` | Owner (`@Prime`) only |
| L2 | Governance / Law | `nucleus/Z-Core/L2-Law/` | RFC process required |
| L3 | Organs / Execution | `organs/D-*/` | Normal development |
| L4 | Operations / Data | `.runtime/`, logs, DB | Runtime, ephemeral |

**Rule of thumb**: The lower the layer number, the more dangerous it is to touch. If you are
writing application code, you should never need to go above L3.

---

## What NOT to Touch (Reserved / Immutable)

The following are protected by the system constitution (`SOUL.md`, axiom S1):

| Path / Area | Why protected |
|---|---|
| `nucleus/Z-Core/L0-Genome/` | Core axioms — physical laws of the system |
| `nucleus/Z-Spore/dna/` | System DNA — read-only archetypes and prime axiom |
| `SOUL.md` | The constitution itself — any change requires `@Prime` sign-off |
| `nucleus/Z-Spore/archetypes/` | Worker/tool blueprints — modify via RFC only |
| `.runtime/workspaces/` | Active task sandboxes — do not modify outside tasks |

**Governance changes** (L2 and above) require:
1. Draft an RFC in `nucleus/Z-Core/L2-Law/`
2. Get reviewed and approved by `@Prime`
3. Propagate changes to archetypes via the `D-Genesis` bootstrap process

---

## See Also

- [SOUL.md](../SOUL.md) — the full digital constitution with formal logic notation
- [CLI_GUIDE.md](./CLI_GUIDE.md) — all commands with examples
- [GETTING_STARTED.md](./GETTING_STARTED.md) — install and run in 15 minutes
- [20-architecture/21-b-os-architecture.md](./20-architecture/21-b-os-architecture.md) — full technical architecture
- [20-architecture/30-bos-uri-contract-protocol.md](./20-architecture/30-bos-uri-contract-protocol.md) — BOS-URI spec
- [30-user-guides/31-holo-swarm-manual.md](./30-user-guides/31-holo-swarm-manual.md) — swarm operator manual
