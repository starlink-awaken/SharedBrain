---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: 20
Constraint: "[!!] System_View_Complete"
Summary: Active architecture state documents for SharedBrain
Updated: 2026-03-13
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



# System Architecture (`docs/20-architecture/`)

This directory contains **current, active architecture state documents** only.

- Process artifacts (reports, summaries, cleanup plans) → `docs/90-internal/archive/architecture-process/`
- Assessments → `docs/90-internal/archive/assessments/`
- Whitepapers → `docs/50-reference/whitepapers/`
- Technical notes → `docs/50-reference/technical-notes/`

---

## Table of Contents

### Core Architecture

| File | Title | Description |
|------|-------|-------------|
| [20-system-architecture.md](20-system-architecture.md) | System Architecture | Overall system structure and four-view model |
| [21-b-os-architecture.md](21-b-os-architecture.md) | B-OS Architecture | B-OS operating system standard definition |
| [22-intent-metabolism-system.md](22-intent-metabolism-system.md) | Intent Metabolism System | Intent metabolism system design |
| [23-cognitive-injection-pipeline.md](23-cognitive-injection-pipeline.md) | Cognitive Injection Pipeline | Cognitive injection mechanism |
| [24-autonomous-phagocytosis-loop.md](24-autonomous-phagocytosis-loop.md) | Autonomous Phagocytosis Loop | System self-evolution mechanism |
| [25-functional-architecture.md](25-functional-architecture.md) | Functional Architecture | Functional module decomposition |
| [26-universal-synapse-analysis.md](26-universal-synapse-analysis.md) | Universal Synapse Analysis | Universal synapse design analysis |
| [27-microkernel-decoupling-design.md](27-microkernel-decoupling-design.md) | Microkernel Decoupling Design | Microkernel and organ decoupling design |
| [28-rule-matrix-architecture.md](28-rule-matrix-architecture.md) | Rule Matrix Architecture | Rule matrix and interceptor design |
| [29-universal-synapse-architecture.md](29-universal-synapse-architecture.md) | Universal Synapse Architecture | Universal synapse architecture definition |
| [30-bos-uri-contract-protocol.md](30-bos-uri-contract-protocol.md) | B-OS URI Contract Protocol | URI-based inter-organ contract protocol |
| [32-rule-layer-restructuring.md](32-rule-layer-restructuring.md) | Rule Layer Restructuring | Rule layer distillation and hierarchy design |
| [33-role-worker-decoupling.md](33-role-worker-decoupling.md) | Role–Worker Decoupling | Role and execution-body decoupling design |

### RFCs

| File | Title | Status |
|------|-------|--------|
| [rfcs/RFC-003-Universal-Storage-DAL.md](rfcs/RFC-003-Universal-Storage-DAL.md) | Universal Storage DAL | Active |

→ See [rfcs/README.md](rfcs/README.md) for the full RFC index and lifecycle guide.

---

## Architecture Views

Every document in this directory should be traceable to one or more of the four canonical views:

| View | Concerns |
|------|----------|
| **Logical** | System layers, module boundaries, component relationships |
| **Physical** | Deployment topology, node distribution, network layout |
| **Development** | Code organisation, build pipeline, dependency graph |
| **Scenario** | Key use-cases, interaction flows, data paths |

---

**Maintainer**: Architecture Team
