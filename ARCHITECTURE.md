---
Type: Document
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain Runtime Architecture

This page is the top-level runtime architecture companion. For the unified product view, start with
[`docs/00-overview/product-architecture-overview.md`](docs/00-overview/product-architecture-overview.md).
For the boundary contract, pair this page with
[`docs/00-overview/runtime-core-vs-growth-surfaces.md`](docs/00-overview/runtime-core-vs-growth-surfaces.md).
The semantic/physical routing matrix lives at
[`docs/20-architecture/42-semantic-physical-mapping-matrix.md`](docs/20-architecture/42-semantic-physical-mapping-matrix.md).

## Runtime thesis

SharedBrain is the runtime control plane of the Workspace / DigitalBrainOS family: the governed
operator home where intent becomes routed execution, inspectable evidence, and durable result-home
artifacts.

## Runtime core

The runtime core is the default path every newcomer and operator should understand first:

- `CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers`
- `task submit -> task status -> results show -> pulse --follow`
- governance, approvals, and observability needed to operate that loop safely

`bos daemon start` runs the runtime core alongside the standalone health server. It does **not**
start MCP; the default runtime remains useful without any ecosystem surface enabled.

## Growth surfaces

Growth surfaces are explicit extension planes layered on top of the runtime core:

- MCP for bounded external tool / IDE bridge use
- plugin / extension packaging for local lifecycle-managed integrations
- federation for trust-domain and topology growth

`bos mcp start` is the explicit MCP entrypoint. Growth surfaces depend on the runtime core and must
never silently redefine it.

## Layered physical architecture

SharedBrain keeps a strict one-way dependency law:

```text
organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore
```

- `organs/D-*` host business/domain behavior
- `nucleus/Z-Microkernel` hosts routing, transport, and daemon/control-plane seams
- `nucleus/Z-Core` hosts law, contracts, and canonical invariants
- `nucleus/Z-Spore` hosts genome/registry/base substrate

No reverse imports are allowed across that arrow.

## Runtime topology

```mermaid
graph TD
    CLI[CLI / bin/bos]
    Daemon[Daemon / control plane]
    Health[Health server]
    Router[BOS-URI routing]
    Exec[D-Execution]
    Memory[D-Memory]
    Governance[D-Governance / approvals]
    Results[Result-home / pulse / results]
    MCP[MCP growth surface]
    Plugin[Plugin growth surface]
    Federation[Federation growth surface]

    CLI --> Daemon
    Daemon --> Health
    Daemon --> Router
    Router --> Exec
    Router --> Memory
    Router --> Governance
    Exec --> Results
    Router -. optional .-> MCP
    Router -. optional .-> Plugin
    Router -. optional .-> Federation
```

## Operator and builder boundary

1. **Newcomer / operator** starts on the runtime core: `bos init`, `bos doctor`, `bos daemon start`,
   then the task/results/pulse loop.
2. **Builder / integrator** enters growth surfaces explicitly after the runtime core is working:
   `bos mcp start` is the first bounded bridge path.
3. **Governance / release** validates when a growth surface may be promoted without replacing the
   core fallback path.

## Source-of-truth surfaces

- Product overview: `docs/00-overview/product-architecture-overview.md`
- Runtime boundary: `docs/00-overview/runtime-core-vs-growth-surfaces.md`
- User first-success path: `QUICKSTART.md`
- Builder MCP handoff: `docs/02-developers/03-api/66-mcp-resources-and-prompts.md`
