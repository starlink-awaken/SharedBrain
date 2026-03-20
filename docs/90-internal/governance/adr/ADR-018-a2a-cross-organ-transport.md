---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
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


# ADR-018: A2A Cross-Organ Import Transport Pattern

**Status**: ACTIVE
**Date**: 2026-03-12
**Supersedes**: None
**Deciders**: SharedBrain Engineering
**Context**: Cross-organ imports in Python create AST-visible violations that the import
topology checker (enforced via `ruff` and custom layer-arrow guards) flags as architectural
boundary breaches.
## Decision

Three complementary techniques are combined, chosen by call-site context:

### 1. TYPE_CHECKING guard — type-only cross-organ references

```python
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Gateway.organs.mcp_server import MCPServer
```

**When to use**: anywhere you only need the type for annotations, not a live object.
The `if TYPE_CHECKING` block is never executed at runtime, so the AST walker sees no
import edge. mypy / pyright still resolve the type fully because they evaluate
`TYPE_CHECKING` as `True`.

### 2. Deferred `__import__()` — runtime cross-organ object loading

```python
def _get_mcp_server() -> "MCPServer":
    MCPServer = __import__(
        "organs.D_Gateway.organs.mcp_server",
        fromlist=["MCPServer"],
    ).MCPServer
    return MCPServer()
```

**When to use**: when you need a live object from another organ at runtime but want to
defer the import until the first call (avoiding circular startup issues and keeping the
module-level AST clean).

### 3. BOS-URI routing — cross-domain runtime communication

```python
result = await self.call_uri("bos://D-Gateway/mcp/route", params)
```

**When to use**: for all cross-*domain* calls (i.e., any call that crosses an organ
boundary in production flow). BOS-URI routing is the canonical A2A transport: calls are
dispatched through the registered `Router`, logged at DEBUG level, and observable via
`/bos/events`.
## Compliance

All new cross-organ references MUST follow one of the three patterns above.
Direct top-level cross-organ `import` statements are **prohibited** and will be
rejected by CI (ruff + topology-checker gate).
