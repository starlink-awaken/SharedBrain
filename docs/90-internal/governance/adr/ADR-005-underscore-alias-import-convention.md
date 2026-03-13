---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
{}
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: ADR
Status: Accepted
Layer: L2
Phase: 1-5
Date: 2024-01-01
Authority: '@Prime, Architecture Committee'
Summary: Organs are imported via Python underscore-alias package names (organs.D_Gateway…); sys.path manipulation and hyphenated-directory imports are forbidden.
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

---

## Context

B-OS domain directories are named with hyphens following the biological
metaphor (`D-Execution`, `D-Memory`, `D-Gateway`, …).  Python's import system
does not allow hyphens in package names; a directory named `D-Gateway` is not
importable as `import D-Gateway`.

Early contributors worked around this in two ways:

1. **`sys.path.insert`** — inserting the organ's parent directory into
   `sys.path` and then importing the hyphenated name as a string via
   `importlib`.
2. **`importlib.import_module("D-Gateway.organs.mcp_server")`** — bypassing
   the normal import machinery.

Both approaches scatter path manipulation across the codebase, are fragile
under refactoring, and confuse static analysis tools (mypy, pylint, IDEs).

Python resolves the issue natively: a directory named `D-Gateway` is accessible
as the package `D_Gateway` (underscore substitution) when the parent is on
`sys.path`, *without* any special machinery.

---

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

---

## Consequences

### Positive
- Imports are readable, statically analysable, and refactoring-safe.
- IDEs (VS Code, PyCharm) can resolve symbols and provide autocomplete.
- `mypy --strict` can type-check cross-organ calls without special plugins.
- Eliminates an entire class of "works on my machine" path-injection bugs.

### Negative / Trade-offs
- The mismatch between directory name (`D-Gateway`) and import name (`D_Gateway`)
  is a persistent source of confusion; must be documented in `CONTRIBUTING.md`
  and onboarding materials.
- Existing code that used `sys.path.insert` required a one-time sweep to
  convert to underscore aliases.
- Adding a new domain requires ensuring `organs/__init__.py` (or PEP 420
  namespace package marker) exists so the new `D-*` dir is discoverable.

---

## Compliance

Evidence of compliance: `ruff` rule `E401` / custom hook `no-sys-path-insert`
runs in CI.  `pyproject.toml` declares `organs`, `nucleus`, and `conductor` as
source roots.  All current organ imports in the codebase use the
`organs.D_Xxx.organs.*` underscore form.
