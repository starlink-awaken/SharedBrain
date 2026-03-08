# B-OS Collaboration Protocols

This directory contains the standardized collaboration protocols that govern
how phases hand off work, how gates are reviewed, and how retrospectives
extract durable principles back into the codebase.

## Protocol Index

| Protocol | File | Purpose |
|----------|------|---------|
| Gate Review | [gate-review-protocol.md](gate-review-protocol.md) | Checklist-based phase exit criteria |
| Retrospective | [retro-protocol.md](retro-protocol.md) | 4-section retro + principle extraction |

## Python Implementation

All protocols are implemented in `conductor/collaboration_protocol.py`:

| Class | Role |
|-------|------|
| `PhaseHandoffProtocol` | Formalized state transfer between phases |
| `GateReviewProtocol` | Checklist + pass/fail gate criteria |
| `RetrospectiveProtocol` | Structured 4-section retrospective |
| `WorkstreamHandshakeProtocol` | Agent ↔ coordinator contract |
| `PrincipleExtractionProtocol` | Retro → AGENTS.md pipeline |

Thinking Paths are implemented in `conductor/thinking_paths.py`:

| Path | Best For |
|------|---------|
| First Principles | Architectural decisions, novel design |
| Adversarial Review | Pre-mortem, security review |
| Constraint First | Technical/capacity planning |
| Multi-Perspective | Committee decisions, trade-offs |
| Scientific Validation | A/B decisions, performance claims |
| Retrospective Extraction | Phase retros, incident reviews |
| Creative Divergence | Brainstorming, feature ideation |

## When to Use Each Protocol

```
Phase N completes
       │
       ▼
GateReviewProtocol.standard(N).run_checks(...)
       │ pass
       ▼
PhaseHandoffProtocol(N, N+1, ...).accept(role)
       │
       ▼
RetrospectiveProtocol(N, ...).save()
       │
       ▼
PrincipleExtractionProtocol(retro).apply()  →  AGENTS.md updated
```
