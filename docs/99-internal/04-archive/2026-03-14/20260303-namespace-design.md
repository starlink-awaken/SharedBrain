---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Namespace design proposal for converging SharedBrain B-OS toward a PEP 420 model.
Tags:
- implementation
- core-evolution
- namespace
- pep-420
---

## 0. 形式化摘要 ≝

```logic
Document(CoreEvolutionNamespaceDesign) :
    Define(Goal)    : 描述 SharedBrain 向 PEP 420 namespace 结构演进的设计方案
    Define(Scope)   : 物理结构、包命名、迁移目标与导入边界
□ (Namespace_Design_Clear ↔ Contributors_can_reason_about_the_target_package_topology)
Constraint: "[!!] Namespace design docs must preserve canonical import boundaries while removing path hacks"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 namespace 结构、包拓扑或导入边界时，参考本页。
>
> **使用时机**:
> 1. 设计新的包命名与目录拓扑时
> 2. 评审 path hack 替代方案时
>
> **禁止行为**:
> - 不要让 namespace 设计引入新的边界反转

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
