---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Phase: 1-5
Date: 2024-01-01
Summary: Organs are imported via Python underscore-alias package names (organs.D_Gateway…);
  sys.path manipulation and hyphenated-directory imports are forbidden.
Tags:
- import-convention
- python-packaging
- underscore-alias
- retrospective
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



# ADR-005: Underscore-Alias Import Convention

**Status:** Accepted
**Date:** 2024-01-01 (retrospective)
**Deciders:** @Prime, Architecture Committee
## Decision

**All organ imports must use the underscore-alias form**:

```python
# Correct
from organs.D_Gateway.organs.mcp_server import MCPServer
from organs.D_Execution.organs.engine.worker import WorkerPool
from organs.D_Memory.organs.fact_graph import FactGraph
```

Forbidden patterns:

```python
# FORBIDDEN — sys.path manipulation
import sys
sys.path.insert(0, "/path/to/organs")
import D-Gateway  # SyntaxError anyway

# FORBIDDEN — importlib with hyphenated string
import importlib
mod = importlib.import_module("D-Gateway.organs.mcp_server")

# FORBIDDEN — any form of dynamic path injection for organ imports
```

Additional rules:

1. `pyproject.toml` / `setup.cfg` must list `organs` (and `nucleus`,
   `conductor`) as namespace packages so the underscore aliases resolve from
   project root.
2. `conftest.py` at project root must add the project root to `sys.path` once
   and only once, for test discovery.
3. Linters (mypy, ruff) are configured to flag `sys.path.insert` calls outside
   `conftest.py`.
## Compliance

Evidence of compliance: `ruff` rule `E401` / custom hook `no-sys-path-insert`
runs in CI.  `pyproject.toml` declares `organs`, `nucleus`, and `conductor` as
source roots.  All current organ imports in the codebase use the
`organs.D_Xxx.organs.*` underscore form.
