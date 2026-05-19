---
Type: Guide
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/AGENTS.md
Layer: L2
Summary: Hybrid-audience capability taxonomy for SharedBrain, mapping capability families to current meaning, maturity, primary surfaces, and canonical next docs.
Tags:
  - product
  - capability-map
  - maturity
  - routing
  - core-concepts
---

## 0. 形式化摘要 ≝

```logic
Document(ProductCapabilityMap) :
    Define(Goal)    : 用统一口径说明 SharedBrain 当前具备哪些能力族、成熟度如何、该从哪个表面进入
    Define(Scope)   : capability families、current product meaning、maturity、primary surfaces/commands、canonical next-doc pointers
□ (Capability_Map_Useful ↔ Reader_can_route_from_product_question_to_the_right_canonical_doc)
Constraint: "[!!] This page is a capability map, not a replacement for README, FEATURES_OVERVIEW, PRODUCT_ARCHITECTURE, or the comprehensive product solution."
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户问“SharedBrain 现在到底有哪些产品能力、成熟到什么程度、下一页该看哪里”时，优先使用本页。
>
> **使用时机**:
> 1. 需要把能力族、成熟度和入口命令放在同一张图里时
> 2. 需要把用户问题路由到正确 canonical 文档，而不是重复写一份大而全总览时
>
> **禁止行为**:
> - 不要把本页扩展成 adoption playbook；那属于 [comprehensive-product-solution.md](comprehensive-product-solution.md)
> - 不要把本页写成深架构讲解；那属于 [../../../PRODUCT_ARCHITECTURE.md](../../../PRODUCT_ARCHITECTURE.md)
> - 不要把实验性 surface 描述成与 runtime 主链同等成熟

# Product Capability Map

This page is a capability map: a hybrid-audience taxonomy of what SharedBrain currently enables, how mature each capability family is, which surfaces expose it, and where to read next.

It explicitly complements rather than replaces the broad solution framing in [comprehensive-product-solution.md](comprehensive-product-solution.md), the architecture walkthrough in [../../../PRODUCT_ARCHITECTURE.md](../../../PRODUCT_ARCHITECTURE.md), the wide historical panorama in [../../../FEATURES_OVERVIEW.md](../../../FEATURES_OVERVIEW.md), and the root overview in [../../../README.md](../../../README.md).

## How to read this map

- **Hybrid audience**: useful for operators, product readers, and implementation teams who need a fast capability taxonomy without diving into every subsystem.
- **Maturity scale**: uses the project’s existing language — `core`, `mature`, `usable-but-narrow`, `emerging`, `experimental`.
- **Primary surfaces**: the commands or user-visible entrypoints most likely to expose the capability today.
- **Read next**: the canonical doc to continue with once you know which family matters.

## Capability family snapshot

| Capability family | Current product meaning | Maturity | Primary surfaces / commands | Canonical next doc |
|---|---|---|---|---|
| Task orchestration / execution | The runtime main chain that turns intent into tracked work across daemon, routing, and workers. | `core` | `bos task submit`, `bos task list`, `bos task status`, `bos call bos://execution/...` | [CLI Guide](../03-guides/cli-guide.md) |
| Memory / knowledge / harvest | Persistent recall, knowledge lookup, and ingestion pipelines that keep work from being purely session-local. | `mature` | `bos memory query`, knowledge lookup surfaces, harvest/FactGraph pipelines | [Canonical Routing Table](../03-guides/canonical-routing-table.md) |
| Governance / approval / security | Guardrails for approvals, governed changes, and security boundaries around runtime use. | `usable-but-narrow` | `bos approval pending`, `bos approval show`, `bos approval submit`, security/audit flows | [Ops Governance Workflow](../../03-operations/ops-governance-workflow.md) |
| Observability / monitoring | CLI-first pulse, health, metrics, and monitoring evidence for proving system state. | `usable-but-narrow` | `bos pulse --follow`, `bos health`, monitoring dashboards/metrics | [Monitoring](../../03-operations/monitoring.md) |
| Federation / gateway | Multi-node routing, gateway surfaces, and bounded federation rollout paths beyond single-node default. | `mature` | `bos swarm nodes`, gateway/federation surfaces, routed BOS-URI calls | [Federation Productization Profile](../../03-operations/federation-productization-profile.md) |
| Extensions / plugins / MCP | Ecosystem expansion surfaces for packaging, installing, and exposing extra capabilities outside the runtime core. | `emerging` | `bos ext`, `bos plugin`, MCP/server integration paths | [Extension Development Guide](../03-guides/extension-dev.md) |

## Task orchestration / execution

**What it enables**: turns user intent into routed, observable, daemon-backed work with task IDs, execution state, and worker/swarm participation.

**Current product meaning**: this is the clearest product mainline today — CLI → daemon/control plane → BOS-URI routing → execution/workers.

**Maturity**: `core`

**Primary surfaces / commands**:
- `bos task submit`
- `bos task list`
- `bos task status`
- `bos call bos://execution/...`

**Read next**:
- [CLI Guide](../03-guides/cli-guide.md)
- [First Task](../01-getting-started/03-first-task.md)
- [Comprehensive Product Solution](comprehensive-product-solution.md)

## Memory / knowledge / harvest

**What it enables**: persistent recall, knowledge graph lookup, and ingestion flows that let SharedBrain reuse context instead of treating every task as stateless.

**Current product meaning**: memory, knowledge, and harvest are real platform capabilities, but they support the runtime chain rather than replacing it as the primary operator entrypoint.

**Maturity**: `mature`

**Primary surfaces / commands**:
- `bos memory query`
- knowledge lookup and FactGraph-oriented recall
- harvest pipelines that ingest external material into reusable system knowledge

**Read next**:
- [Canonical Routing Table](../03-guides/canonical-routing-table.md)
- [Key Concepts](key-concepts.md)
- [Comprehensive User Guide](../03-guides/comprehensive-user-guide.md)

## Governance / approval / security

**What it enables**: policy checkpoints, approval flows, and security boundaries that stop runtime changes from becoming unaudited side effects.

**Current product meaning**: approvals and governance are operationally important, but today they are strongest in explicit controlled flows rather than as a universal product layer for every action.

**Maturity**: `usable-but-narrow`

**Primary surfaces / commands**:
- `bos approval pending`
- `bos approval show`
- `bos approval submit`
- governed workflow and security review paths

**Read next**:
- [Ops Governance Workflow](../../03-operations/ops-governance-workflow.md)
- [Security Best Practices](../../50-reference/security-best-practices.md)
- [Runbook](../../03-operations/runbook.md)

## Observability / monitoring

**What it enables**: live pulse streaming, health confirmation, metrics evidence, and monitoring context for runtime validation and incident handling.

**Current product meaning**: observability exists and is useful now, but richer dashboard/topology surfaces are still narrower than the CLI-first runtime core.

**Maturity**: `usable-but-narrow`

**Primary surfaces / commands**:
- `bos pulse --follow`
- `bos health`
- metrics, alerting, and monitoring dashboards

**Read next**:
- [Monitoring](../../03-operations/monitoring.md)
- [Runbook](../../03-operations/runbook.md)
- [CLI Guide](../03-guides/cli-guide.md)

## Federation / gateway

**What it enables**: node discovery, routed cross-node calls, and federation-aware deployment profiles when a single-node control domain is no longer enough.

**Current product meaning**: federation and gateway capabilities are meaningful and fairly strong, but the default product path still starts with bounded single-node success before wider rollout.

**Maturity**: `mature`

**Primary surfaces / commands**:
- `bos swarm nodes`
- gateway and federation control surfaces
- routed BOS-URI calls across nodes and domains

**Read next**:
- [Federation Productization Profile](../../03-operations/federation-productization-profile.md)
- [CLI Guide](../03-guides/cli-guide.md)
- [Architecture Intro](architecture-intro.md)

## Extensions / plugins / MCP

**What it enables**: ecosystem growth through packaged extensions, local plugins, and MCP-facing integrations without redefining the runtime core.

**Current product meaning**: extensions, plugins, and MCP are important ecosystem directions, but depth and consistency still vary by surface and workflow.

**Maturity**: `emerging`

**Primary surfaces / commands**:
- `bos ext`
- `bos plugin`
- MCP/server integration paths

**Read next**:
- [Extension Development Guide](../03-guides/extension-dev.md)
- [Role Ecosystem Packaging](../03-guides/role-ecosystem-packaging.md)
- [CLI Guide](../03-guides/cli-guide.md)

## Capability → canonical doc

| Capability | Canonical doc | Why this is the next stop |
|---|---|---|
| Task submission & task state | [CLI Guide](../03-guides/cli-guide.md) | Command contract, daemon boundary, and task surface behavior live here. |
| Memory recall & knowledge lookup | [Canonical Routing Table](../03-guides/canonical-routing-table.md) | It routes readers from user-facing questions to the canonical doc set without duplicating a second SSOT. |
| Approvals & governed changes | [Ops Governance Workflow](../../03-operations/ops-governance-workflow.md) | It defines the canonical governed journey and expected evidence chain. |
| Live pulse, metrics, and topology evidence | [Monitoring](../../03-operations/monitoring.md) | It is the focused observability reference for metrics and monitoring surfaces. |
| Federation rollout boundary | [Federation Productization Profile](../../03-operations/federation-productization-profile.md) | It explains the bounded deployment tiers and approval expectations for federation. |
| Extensions, plugins, and MCP packaging | [Extension Development Guide](../03-guides/extension-dev.md) | It is the canonical next page for building and packaging extension-style surfaces. |

## Boundary reminder

Use this page to answer **“which capability family am I dealing with, how real is it today, and which doc should I open next?”**

Do **not** use this page as the project’s only overview:
- use [comprehensive-product-solution.md](comprehensive-product-solution.md) for product framing and adoption path,
- use [../../../PRODUCT_ARCHITECTURE.md](../../../PRODUCT_ARCHITECTURE.md) for deep architecture,
- use [../../../FEATURES_OVERVIEW.md](../../../FEATURES_OVERVIEW.md) for wide feature inventory and historical panorama,
- use [../../../README.md](../../../README.md) for root orientation and repository entry.

---

*Last Updated: 2026-05-15*
