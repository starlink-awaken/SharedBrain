---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Plain-English architecture guide for developers new to SharedBrain B-OS.
Tags:
- reference
- architecture
- onboarding
- plain-english
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureGuidePlainEnglish) :
    Define(Goal)    : 用更易读的方式解释 SharedBrain B-OS 架构设计原因
    Define(Scope)   : 微内核、organs、路由、运行模型与设计动机
□ (Architecture_Guide_Clear ↔ New_readers_can_understand_why_the_system_is_structured_this_way)
Constraint: "[!!] Plain-English docs must stay consistent with the canonical architecture guides"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户需要“通俗版架构解释”时，优先用本页，再补充正式架构文档链接。
>
> **使用时机**:
> 1. 新开发者理解系统结构时
> 2. 需要非形式化架构说明时
>
> **禁止行为**:
> - 不要让本页与正式架构文档出现语义冲突

# Architecture Guide (Plain English)

> **Audience**: New developers who need to understand *why* the system is structured the way
> it is, without wading through formal logic notation.
> For the full formal specification see [`SOUL.md`](../SOUL.md) and
> [`docs/20-architecture/21-b-os-architecture.md`](./20-architecture/21-b-os-architecture.md).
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
