---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: "@Prime"
Layer: L0
Domain: Overview
Summary: Boundary companion for distinguishing SharedBrain runtime core from opt-in growth surfaces.
Tags: [overview, runtime-core, growth-surfaces, boundary]
Authority: docs/AGENTS.md
---

# SharedBrain Runtime Core vs Growth Surfaces

## Runtime core

Runtime core is the default path every reader should understand before extending the system:

- CLI / daemon / BOS-URI / result-home loop
- task submit / inspect / pulse / results workflow
- governance and observability seams needed to operate the runtime safely

## Growth surfaces

Growth surfaces are opt-in extension planes:

- MCP / plugin / federation
- external tool bridges
- ecosystem integration surfaces that depend on the runtime core rather than replace it

## Relationship model

| Question | Runtime core | Growth surfaces |
|---|---|---|
| Is it required for first-success? | Yes | No |
| Does it host the default task/results loop? | Yes | No |
| Does it extend the runtime into external systems? | Sometimes | Yes |

## Common misreads

1. MCP exists, so MCP must be the default first hop — **wrong**; the default first hop is still the CLI/daemon runtime path.
2. Plugins and federation are required before the runtime is useful — **wrong**; they are growth surfaces entered when extension is needed.
3. The overview hub and this page do the same job — **wrong**; the overview hub explains the whole product, this page explains the boundary.
