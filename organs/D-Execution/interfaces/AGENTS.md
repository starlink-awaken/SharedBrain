---
Type: Navigator
Layer: L3
Domain: D-Execution
Owner: '@Prime'
Created: '2026-03-09'
---

# D-Execution Interfaces

> Interface contracts for CLI adapters in the Meta-Swarm Protocol.

## Overview

This module defines the interface contracts for external CLI agent adapters (e.g., Claude Code, Copilot).

## Interfaces

| Interface | Purpose |
|-----------|---------|
| `ICliAdapter` | Abstract base for CLI agent adapters |

## Usage

```python
from organs.D_Execution.interfaces import ICliAdapter

class ClaudeCodeAdapter(ICliAdapter):
    ...
```

## Constraints

- All adapters MUST implement `ICliAdapter`
- Adapters should inherit from `BaseMembrane` for membrane compliance
- Cross-domain calls via BOS-URI
