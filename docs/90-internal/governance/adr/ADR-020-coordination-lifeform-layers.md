---
Type: ADR
Status: PROPOSED
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: docs/90-internal/governance/adr/README.md
Layer: L4
Domain: governance
Module: adr
Summary: Elevate Coordination and Sovereign Lifeform as first-class architectural layers while preserving the existing runtime dependency law.
Keywords:
- adr
- architecture
- coordination
- hive
- sovereignty
- swarm
---

## 0. 形式化摘要 ≝

```logic
Decision(Elevate_Coordination_And_Lifeform_Layers) :
    Define(Goal)    : 正式承认 SharedBrain 的 Coordination Layer 与 Sovereign Lifeform Layer
    Define(Scope)   : 架构表达、边界、约束、后续治理动作
□ (Decision_Useful ↔ Future_changes_can_be_reviewed_against_explicit_layer_semantics)
Constraint: "[!!] Preserve physical runtime law and avoid premature root-level replatforming"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当 agent 需要判断一项变更属于 orchestration concern、lifeform concern、还是纯 domain capability concern 时，优先使用本 ADR。
>
> **使用时机**:
> 1. 新增 swarm / hive / cockpit / workflow 相关设计时
> 2. 评估是否需要新目录、新 contract、或新 control plane 时
>
> **禁止行为**:
> - 不要把本 ADR 误读为“马上重排所有根目录”

# ADR-020: Elevate Coordination and Sovereign Lifeform as First-Class Architectural Layers

**Status**: PROPOSED  
**Date**: 2026-03-27  
**Supersedes**: None  
**Deciders**: @Prime / Architecture Council

## Context

SharedBrain 当前的物理 runtime dependency law 为：

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

这条依赖律是稳定且必要的，但系统语义已超出“microkernel + organs”：

- `D-Governance` / `D-Execution` 已承担 workflow、conductor、orchestration、phase/cycle 等跨域协调职责
- `nucleus/interfaces` / `D-Genesis` / `D-Gateway` / `D-Memory` 已承担 HiveNode、NodeAssembly、lineage、possession、cockpit、queen/template 等数字生命职责

当前问题不是能力缺失，而是**高层语义缺少正式架构命名与边界**，导致：

- coordination 语义分散
- lifeform 语义分散
- docs 与 code 的表达层级不一致
- swarm / hive 演进路径不够清晰

## Decision

在**不改变现有物理 runtime dependency law** 的前提下，正式提升两个一等架构层：

### 1. Coordination Layer

负责：
- workflow
- conductor
- orchestration
- scheduler
- phase / cycle
- delegation
- control plane
- cross-domain coordination

主要实现位置：
- `organs/D-Governance`
- `organs/D-Execution`
- `nucleus/Z-Microkernel`
- `nucleus/interfaces`

### 2. Sovereign Lifeform Layer

负责：
- HiveNode
- NodeAssembly
- lineage
- sovereignty
- template / queen / hive spawning
- possession
- cockpit
- native / collective runtime modes
- memory mounts / tool realization / identity continuity

主要实现位置：
- `nucleus/interfaces`
- `organs/D-Genesis`
- `organs/D-Memory`
- `organs/D-Gateway`
- `organs/D-Governance`

## Architectural Model

SharedBrain 的正式表达更新为：

1. Primal Substrate Layer  
   `nucleus/Z-Spore`
2. Constitution & Law Layer  
   `SOUL.md` + `nucleus/Z-Core`
3. Kernel Substrate Layer  
   `nucleus/Z-Microkernel`
4. Capability Domains Layer  
   `organs/D-*`
5. Coordination Layer  
   cross-domain overlay
6. Sovereign Lifeform Layer  
   cross-domain overlay
7. External Surfaces Layer  
   `bin/` / CLI / daemon / API / MCP / cockpit

## Constraints

This decision **does not introduce a new root runtime domain**.

The physical dependency law remains:

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

Coordination Layer 与 Sovereign Lifeform Layer 是 **architectural overlays**，应通过：

- contracts
- interfaces
- ownership boundaries
- review rules
- protocol design

来落地，而不是立即通过大规模目录迁移落地。

## Rationale

本决策优于“保持现状不命名”与“立即大规模重构目录”的原因：

- 保留当前可工作的骨架
- 提升系统真实语义表达
- 为多机、多角色、多层级 swarm/hive 演进提供清晰抽象
- 避免过早 physical replatform 带来的高迁移风险
- 与当前 repo 的 compatibility-first 演进路径一致

## Consequences

### Positive
- 架构叙事统一
- workflow / orchestration 归属更清晰
- hive / lifeform / cockpit / possession 归属更清晰
- 未来 swarm mode 的设计评审有明确落点
- README / ARCHITECTURE / protocol docs 可统一升级

### Negative
- 短期内需要补 contracts 与 ownership mapping
- 若只改文档不加 review gate，会重新退化成隐式层
- 需要逐步清理术语分叉：role / worker / node / hive / possession / cockpit

## Non-Goals

本 ADR 不做以下事情：

- 不立即重组 `organs/`、`nucleus/`、`bin/` 顶层目录
- 不立即引入新的 root runtime package
- 不一次性重写 orchestration / hive / federation 实现
- 不改变 `bos://` 作为跨域调用优先路径的原则

## Required Follow-Up

1. 在 `README.md` 与 `ARCHITECTURE.md` 中采用新的正式架构图
2. 为 Coordination Layer 建立 contract map
3. 为 Sovereign Lifeform Layer 建立 contract map
4. 明确各域 ownership
5. 为未来 swarm changes 增加 architecture review checklist

## Review Trigger

当以下任一情况出现时，必须重新审视本 ADR：

- 引入 cluster-wide control plane
- 引入 distributed session / possession store
- 引入 remote worker scheduling
- 引入 HiveNode / NodeAssembly 的正式 registry
- 准备进行 root-level physical replatform
