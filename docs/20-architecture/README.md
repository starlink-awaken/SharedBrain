---
Type: Index
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: L2
Constraint: '[!!] System_View_Complete'
Summary: Index of current, active architecture state documents for SharedBrain B-OS.
Tags:
- architecture
- index
- system-view
- navigation
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureIndex) :
    Define(Goal)    : 为读者和 agent 提供当前架构状态文档的统一入口
    Define(Scope)   : 逻辑、物理、开发和场景四类架构视图
□ (Architecture_Navigation_Clear ↔ Readers_can_find_the_right_architecture_view_quickly)
Constraint: "[!!] Architecture index must point only to active state documents"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务需要系统设计、层级边界或协议理解时，先从本页进入对应架构视图。
>
> **使用时机**:
> 1. 需要定位权威架构文档时
> 2. 需要区分 active architecture docs 与 archive 时
>
> **禁止行为**:
> - 不要把归档过程文档当成当前架构规范

# System Architecture (`docs/20-architecture/`)

This directory contains **current, active architecture state documents** only.

- Process artifacts (reports, summaries, cleanup plans) → `docs/90-internal/archive/architecture-process/`
- Assessments → `docs/90-internal/archive/assessments/`
- Whitepapers → `docs/50-reference/whitepapers/`
- Technical notes → `docs/50-reference/technical-notes/`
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
