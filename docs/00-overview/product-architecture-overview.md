---
Type: Documentation
Status: ACTIVE
Version: 11.0.0
Owner: "@Prime"
Layer: L0
Domain: Overview
Summary: Unified product architecture, core journeys, and runtime-boundary hub for SharedBrain.
Tags: [overview, architecture, journeys, runtime-core, growth-surfaces]
Authority: docs/AGENTS.md
---

# SharedBrain B-OS - Unified Product Architecture and Core Journeys

> **Positioning:** Trusted runtime control plane / operator home / result-home  
> **Use this page for:** the official product overview, architecture map, journey map, and next-step routing

## What SharedBrain is

SharedBrain is the family-aware runtime control plane: the governed runtime stage where intent becomes routed work, inspectable evidence, and durable result-home outcomes.
Start here when you need the official big-picture explanation before diving into task docs or architecture deep dives.

## Main scenarios

| Scenario | Primary user | Start here | Why it matters |
|---|---|---|---|
| first-success / newcomer | New user | `QUICKSTART.md` -> `docs/01-users/01-getting-started/03-first-task.md` | Complete the shortest meaningful runtime journey |
| operator / on-call | Operator | `docs/03-operations/README.md` | Observe, approve, and recover routed work |
| builder / integrator | Builder | `docs/01-users/03-guides/cli-guide.md` | Extend the runtime and connect external capability surfaces |

## Unified product architecture

```mermaid
flowchart TD
    Entry[README / QUICKSTART] --> Core[Runtime core<br/>CLI + daemon + BOS-URI + results]
    Core --> Govern[Governance / observability seams<br/>approval + evidence + monitoring]
    Core --> Growth[Growth surfaces<br/>MCP + plugins + federation]
    Govern --> Operators[Operators / reviewers / maintainers]
    Growth --> External[External tools and ecosystem systems]
```

## Core user journeys

```mermaid
flowchart LR
    A[Enter from README / QUICKSTART] --> B[First-success task]
    B --> C[Observe / inspect / approve]
    C --> D[Result-home]
    D --> E[Continue as operator or builder]
```

## Runtime core vs growth surfaces

| Surface | Default expectation | When to read next |
|---|---|---|
| Runtime core | 必须先理解 CLI、daemon、BOS-URI、task/results/pulse loop | Before using SharedBrain day to day |
| Growth surfaces | 按需理解 MCP、plugin、federation | When extending or integrating the runtime |

For the full boundary explanation, read [Runtime core vs growth surfaces](runtime-core-vs-growth-surfaces.md).

## Where to go next

- Need the first-success path: [QUICKSTART.md](../../QUICKSTART.md)
- Need the executable first task: [docs/01-users/01-getting-started/03-first-task.md](../01-users/01-getting-started/03-first-task.md)
- Need runtime CLI details: [docs/01-users/03-guides/cli-guide.md](../01-users/03-guides/cli-guide.md)
- Need operations entry: [docs/03-operations/README.md](../03-operations/README.md)
- Need the boundary explanation: [Runtime core vs growth surfaces](runtime-core-vs-growth-surfaces.md)
