---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Phase: 6-9
Date: 2026-01-15
Summary: BOS-URI (bos://domain/resource/action) adopted as the canonical cross-domain
  communication protocol to enforce layer purity and decouple organs.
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
