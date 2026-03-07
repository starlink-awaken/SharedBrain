---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for Microkernel_Decoupling_Design.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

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
