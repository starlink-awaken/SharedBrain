---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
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
{}
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: ADR
Status: Accepted
Layer: L2
Phase: 6-9
Date: 2026-01-15
Authority: '@Prime, @Architect'
Summary: BOS-URI (bos://domain/resource/action) adopted as the canonical cross-domain communication protocol to enforce layer purity and decouple organs.
Tags:
  - bos-uri
  - cross-domain
  - routing
  - architecture
  - phase-6-9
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



# ADR-006: BOS-URI Cross-Domain Communication Protocol

**Status:** Accepted
**Date:** 2026-01-15
**Deciders:** @Prime, @Architect
**Supersedes:** [ADR-003](./ADR-003-bos-uri-cross-domain-protocol.md) — BOS-URI Cross-Domain Protocol (retrospective)

---

## Context

B-OS is structured as a set of independent biological domains (`D-Execution`,
`D-Memory`, `D-Economy`, `D-Gateway`, `D-Immunity`, etc.), each encapsulating
its own organs and internal state. As the system grew beyond a single domain,
inter-domain communication became necessary — workers in `D-Execution` needed
to debit energy from `D-Economy`; planners needed to query facts from
`D-Memory`; organs needed to trigger governance checks in `D-Immunity`.

The naive approach of direct Python imports across domain boundaries creates
coupling, makes unit testing painful (mocking an entire domain), and forecloses
future possibilities like remote execution or async dispatch. We needed a
uniform, introspectable protocol that treats each domain as a black box
accessible only through its published surface area.

---

## Decision

Adopt the **BOS-URI scheme** for all cross-domain calls:

```
bos://{domain}/{resource}/{action}
```

Examples found throughout the codebase:

| URI | Purpose |
|-----|---------|
| `bos://execution/intent/digest` | Submit intent for metabolic processing |
| `bos://execution/task/list` | List active metabolic particles |
| `bos://execution/swarm/radar` | Query worker swarm status |
| `bos://memory/fact_graph/query` | Retrieve facts from memory domain |
| `bos://economy/ledger/balance` | Query EU balance |
| `bos://execution/log` | Retrieve recent execution log entries |
| `bos://tool/sys.shell/execute` | Invoke a registered tool |

The canonical router is `BosURIRouter` in
`organs/D-Execution/organs/uri_router.py`. Resolution follows this priority:

1. **Local domain map** — registered organ modules loaded at daemon start
2. **SynapseRegistry discovery** — for capabilities discovered at runtime
3. **Fallback** — graceful degradation when domain unavailable

For cross-node federation, `CrossNodeURIRouter` extends this with the form:
`bos://node-{node_id}/{domain}/{resource}/{action}`.

At the CLI layer, `bos_call()` in `bin/bos_cli/` wraps HTTP `POST` to the
daemon's REST gateway, which then resolves the BOS-URI internally.

---

## Rationale

**Layer purity**: No organ in `D-Execution` imports directly from `D-Memory`.
Every cross-domain call goes through a URI string resolved at runtime, so the
import graph stays acyclic and testable.

**Testability**: Unit tests can mock `BosURIRouter.dispatch()` rather than
importing an entire domain. Domain tests in `tests/unit/organs/` confirm this
pattern — conftest fixtures provide `BaseMembrane` without triggering transitive
domain imports.

**Introspectability**: Every dispatch is a named URI. AOP wrappers (e.g.,
`TraceIntegrator` — see ADR P10-003) can intercept all cross-domain calls at a
single choke point in `uri_router.py`.

**Future remote execution**: The URI scheme maps cleanly to HTTP, gRPC, or
message queue dispatch. Changing the transport does not require changing
any call-site code.

---

## Consequences

### Positive
- Zero direct cross-domain Python imports at module load time
- `BosURIRouter` is the single auditable choke-point for all cross-domain traffic
- Distributed tracing (`TraceContext` spans) can be injected transparently
- CLI and daemon share identical call syntax: `bos call bos://domain/resource/action`
- Federation to remote nodes requires only the URI scheme extension, not new call-site changes

### Negative
- Adds one layer of indirection; direct function calls are faster than URI dispatch
- String-based routing means type errors are runtime, not compile-time
- Developers must register URIs in the router; undiscovered URIs fail at runtime
- Cross-domain calls in hot paths (e.g., per-task EU debit) incur dispatch overhead

---

## Alternatives Considered

**Direct Python imports across domains**: Rejected. Creates circular import risk,
couples test setups to full domain graphs, and prevents independent organ
deployment.

**Shared interface module**: A shared `interfaces/` package that all domains
import. Partially adopted for `IOrgan` and `IURIRouter`, but insufficient for
runtime-resolved dispatch (you cannot call a method on an interface you haven't
imported).

**Message queue (async)**: Considered for high-throughput paths. Deferred; adds
operational complexity (broker availability) before the system reaches scale
that justifies it. BOS-URI dispatch can be made async without changing call
sites.
