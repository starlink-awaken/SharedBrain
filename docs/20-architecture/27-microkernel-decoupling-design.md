---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Decoupling design between the microkernel safety layer and execution implementations.
Tags:
- architecture
- microkernel
- decoupling
- execution
---

## 0. 形式化摘要 ≝

```logic
Document(MicrokernelDecouplingDesign) :
    Define(Goal)    : 说明微内核安全层如何与具体执行实现解耦
    Define(Scope)   : BaseMembrane、ExecutionCoordinator 依赖边界与隔离原则
□ (Decoupling_Design_Clear ↔ Readers_can_identify_hidden_runtime_coupling_and_its_remedy)
Constraint: "[!!] Decoupling docs must preserve the layer arrow and avoid legitimizing reverse dependencies"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及内核/执行层耦合、BaseMembrane 边界或依赖倒灌时，使用本页。
>
> **使用时机**:
> 1. 审视微内核与 organ 执行边界时
> 2. 分析 BaseMembrane 依赖风险时
>
> **禁止行为**:
> - 不要把临时兼容手段写成架构长期目标

# Microkernel & Domain Decoupling Design

## 1. Problem Statement
The current `BaseMembrane` (L3 Infrastructure) has a direct, late-import dependency on `ExecutionCoordinator` (L3 Organ). This creates a hidden coupling between the Microkernel's safety layer and a specific execution implementation, violating the fractal isolation principle.

## 2. Decoupled Architecture

### 2.1 The "Postman" Pattern
Instead of organs calling each other, they will hand off "Envelopes" to the Microkernel's nervous system.

- **Component**: `nucleus/Z-Microkernel/engine/messenger.py`
- **Method**: `Messenger.dispatch(envelope: MessageEnvelope)`
- **Logic**:
  1. Receive envelope from Organ A.
  2. Consult `URIRouter` to find the handler for `envelope.target`.
  3. Execute handler and return `Receipt`.

### 2.2 Membrane Refactor
`BaseMembrane` will no longer import any `organs/*` files.

**Old Implementation**:
```python
def _report_to_economy(self, amount):
    from execution_coordinator import Coordinator
    Coordinator.call("bos://economy/ledger/consume", ...)
```

**New Implementation**:
```python
def _report_to_economy(self, amount):
    envelope = MessageEnvelope(
        target="bos://economy/ledger/consume",
        payload={"amount": amount, ...}
    )
    self.messenger.send(envelope) # messenger is injected during init
```

## 3. Dependency Graph Transformation
- **Before**: `Microkernel` <--> `Execution` (Circular Risk)
- **After**: `Microkernel` (Core) -> `Interfaces` <- `Domains` (Stable)

## 4. Implementation Steps
1. Define `IMessenger` interface in `nucleus/interfaces/`.
2. Implement `SystemMessenger` in `nucleus/Z-Microkernel/engine/`.
3. Update `bootloader.py` to inject the messenger instance into every organ during the ignition sequence.
