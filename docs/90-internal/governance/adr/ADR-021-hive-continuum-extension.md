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
Summary: Extend ADR-020 via Project HIVE-CONTINUUM, making multimodal surfaces, continuity, federation, and legacy continuity explicit reviewable seams.
Keywords:
- adr
- architecture
- continuity
- federation
- multimodal
- legacy
- swarm
---

## 0. 形式化摘要 ≝

```logic
Decision(Extend_ADR020_With_HIVE_CONTINUUM) :
    Define(Goal)    : 在不改变物理依赖律的前提下，为 SharedBrain 第二阶段架构增长命名并治理
    Define(Scope)   : multimodal surfaces, continuity plane, federation plane, legacy continuity
□ (Decision_Useful ↔ Recent_P6_P8_growth_becomes_reviewable_without_root_replatforming)
Constraint: "[!!] HIVE-CONTINUUM extends ADR-020; it does not replace it"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当 agent 需要判断 voice/dashboard/session continuity/family hive/collective mind/legacy continuity 属于哪个架构语义，以及它们是否需要新 root 包时，优先使用本 ADR。
>
> **使用时机**:
> 1. 新增多模态 surface、continuity、family/federation、legacy 功能时
> 2. 评估 ADR-020 是否已不足以描述当前代码形态时

# ADR-021: Extend ADR-020 with Project HIVE-CONTINUUM

**Status**: PROPOSED  
**Date**: 2026-03-27  
**Extends**: ADR-020  
**Deciders**: @Prime / Architecture Council

## Context

ADR-020 已正式承认：

- Coordination Layer
- Sovereign Lifeform Layer

这一步解决了“高层语义没有名字”的问题。

但在其后落地的 P6-P8 代码中，SharedBrain 又出现了更具体的第二阶段增长：

- `D-Voice`、dashboard、MCP voice handlers 让 **multimodal surfaces** 成为明确的 runtime surface family
- `session_store`、`session_sync`、`context_migration`、`conflict_resolution` 让 **continuity** 成为跨设备、跨会话的真实协议面
- `family_hive`、`collective_mind` 让 **federation / collective cognition** 成为高于单节点 lifeform 的治理对象
- `legacy_keeper` 让 **legacy continuity** 成为被治理的主权记忆连续体

当前问题不再只是“缺少层名”，而是：

- wave-2 seams 已经出现，但尚未正式命名
- public surface、truth object、ownership boundary 尚未完全对齐
- 如果不治理，后续 voice / continuity / federation / legacy 代码会继续被误归类成零散 feature

## Decision

正式采用第二阶段架构计划名：

**Project HIVE-CONTINUUM / 蜂巢连续体计划**

该计划以 ADR-020 为基础，显式命名四个 wave-2 seams：

### 1. Multimodal Surface Mesh

负责：
- voice I/O
- dashboard / cockpit operator surfaces
- MCP-exposed voice actions
- future multimodal ingress convergence

术语约束：
- `dashboard` 默认指 observability surface
- `cockpit` 默认指 sovereign control surface
- 二者不得再被当作同义词混用

### 2. Continuity Plane

负责：
- session persistence
- device registry / sync
- context mobility
- migration integrity
- conflict convergence

### 3. Federation & Collective Cognition Plane

负责：
- family hive membership
- cross-twin sharing / delegation
- deliberation
- federated learning / collective inference
- multi-node governance semantics above single-node sovereignty

### 4. Legacy Continuity Subplane

负责：
- memory export
- identity transfer
- archive / restore
- governed long-term continuity

## Architectural Rule

HIVE-CONTINUUM **does not add a new physical root runtime layer**.

The physical dependency law remains:

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

The extension is semantic / contractual / governance-oriented.

## Rationale

This decision is preferable to either:

- pretending the new code is “just more features”
- or prematurely replatforming the filesystem into new root domains

because it:

- preserves the current working runtime skeleton
- makes second-stage growth reviewable
- gives ownership names for voice, continuity, federation, and legacy
- aligns public docs with actual code shape
- keeps the path open for future distributed swarm architecture without forcing an early replatform

## Consequences

### Positive
- architecture reviews can classify recent growth correctly
- continuity and federation semantics become explicit
- dashboard / MCP / voice surfaces are easier to keep thin
- future swarm-mode work gets clearer nouns and contract anchors

### Negative
- more contract documents must now be maintained
- ownership expectations become stricter
- wave-2 changes will need explicit review gates rather than “feature-only” treatment

## Non-Goals

This ADR does **not**:

- create a new root runtime package
- require immediate directory migration
- declare `bin/` / dashboard / MCP handlers as truth sources
- merge all continuity or federation code into one module immediately

## Required Follow-Up

1. Extend the vNext layer model with HIVE-CONTINUUM seams
2. Add a dedicated contract map for wave-2 surfaces
3. Update the architecture program to carry the plan name
4. Route future continuity / federation / legacy changes through explicit architecture review

## Review Trigger

Re-open this ADR when any of the following appears:

- cluster-wide identity continuity
- distributed possession/session substrate
- remote multimodal cockpit control plane
- family / collective registry as shared infrastructure
- credential-transfer policy interacting with legacy transfer
