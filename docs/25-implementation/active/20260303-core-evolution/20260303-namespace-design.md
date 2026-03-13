---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260303-namespace-design.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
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



# SharedBrain B-OS Namespace Design (PEP 420)

## 1. Physical Structure
The project will move from a flat root structure to a nested `bos` namespace.

### 1.1 Root Package: `bos`
- `bos/` (Namespace package, no `__init__.py`)

### 1.2 Nucleus Layer: `bos.nucleus`
- `bos/nucleus/spore/`: DNA, Archetypes, Engine (from `nucleus/Z-Spore/`)
- `bos/nucleus/core/`: Governance, Law, Intent (from `nucleus/Z-Core/`)
- `bos/nucleus/microkernel/`: Routing, Bus, Membrane (from `nucleus/Z-Microkernel/`)

### 1.3 Organs Layer: `bos.organs`
- `bos/organs/execution/`: Orchestration (from `organs/D-Execution/`)
- `bos/organs/economy/`: Energy Ledger (from `organs/D-Economy/`)
- `bos/organs/memory/`: Multi-layer memory (from `organs/D-Memory/`)
- `bos/organs/immunity/`: Security (from `organs/D-Immunity/`)
- `bos/organs/genesis/`: Evolution (from `organs/D-Genesis/`)
- `bos/organs/excretion/`: Cleanup (from `organs/D-Excretion/`)
- `bos/organs/gateway/`: External Bridge (from `organs/D-Gateway/`)

## 2. Import Mapping
- `from nucleus.interfaces import IOrgan` -> `from bos.nucleus.microkernel.interfaces import IOrgan`
- `from base_membrane import BaseMembrane` -> `from bos.nucleus.microkernel.base_membrane import BaseMembrane`
- `from execution_coordinator import Coordinator` -> `from bos.organs.execution.coordinator import Coordinator`
