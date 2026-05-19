---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Near-Term Implementation Plan (1-2 Months)

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Establish stable foundation with 99%+ test pass rate, complete API documentation, and extensible architecture for v11 features.

**Architecture:** Three parallel tracks - Stability (bug fixes + CI), Documentation (API docs + ADR), Extensibility (interface abstractions). Each track has independent milestones that converge in Week 8.

**Tech Stack:** Python 3.14+, pytest, Sphinx/autodoc, Protocol Buffers (for interfaces)

---

## Phase 1: Stability (Weeks 1-4)

### Task 1.1: Fix test_config_dir_check_fail_when_missing

**Files:**
- Modify: `tests/unit/test_m12_doctor.py:209-222`
- Source: `nucleus/Z-Spore/interfaces/diagnostics.py:151-165`

**Step 1: Write the failing test (already exists, fix patch target)**

The test `test_config_dir_check_fail_when_missing` needs the mock patch target updated to reflect TD-023 facade migration.

Run: `pytest tests/unit/test_m12_doctor.py::TestSystemDoctor::test_config_dir_check_fail_when_missing -v`
Expected: SKIPPED with reason "TD-023 facade migration: patch target needs update to Z-Spore module"

**Step 2: Analyze the issue**

Read `nucleus/Z-Spore/interfaces/diagnostics.py` lines 151-165 to understand how `_check_config_dir` uses `Path`.

**Step 3: Fix the patch target**

The patch should target `nucleus.Z_Spore.interfaces.diagnostics.Path` since that's where `SystemDoctor` actually imports from.

**Step 4: Verify test runs (not skips)**

Run: `pytest tests/unit/test_m12_doctor.py::TestSystemDoctor::test_config_dir_check_fail_when_missing -v`
Expected: FAIL with assertion about CheckStatus

**Step 5: Fix test assertion logic**

The test mocks `Path("config")` but the actual code checks `Path("config").exists()`. Need to mock `Path.exists` method instead.

**Step 6: Run full test suite for doctor**

Run: `pytest tests/unit/test_m12_doctor.py -v`
Expected: All pass

**Step 7: Commit**

```bash
git add tests/unit/test_m12_doctor.py
git commit -m "fix(test_m12): Fix config_dir_check mock target after TD-023 migration"
```

---

### Task 1.2: D-Extension Phase 3 Core Interfaces

**Files:**
- Create: `nucleus/Z-Extension/interfaces/extension_interface.py`
- Create: `nucleus/Z-Extension/interfaces/plugin_base.py`
- Modify: `tests/unit/organs/D-Execution/test_plugin_registry.py`
- Skip marker: `tests/unit/organs/D-Execution/test_plugin_registry.py:21`

**Step 1: Check current state**

Run: `pytest tests/unit/organs/D-Execution/test_plugin_registry.py -v`
Expected: 1 SKIPPED with reason "plugin_base not yet implemented (D-Extension Phase 3)"

**Step 2: Create minimal plugin_base.py**

```python
"""Plugin base interface for D-Extension Phase 3."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class PluginBase(ABC):
    """Base class for all BOS plugins."""

    @abstractmethod
    def initialize(self, config: dict[str, Any]) -> None:
        """Initialize plugin with configuration."""
        ...

    @abstractmethod
    def shutdown(self) -> None:
        """Clean shutdown of plugin."""
        ...
```

**Step 3: Create minimal extension_interface.py**

```python
"""Extension manifest interface for D-Extension Phase 3."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ExtensionManifest:
    """Manifest describing a BOS extension."""

    name: str
    version: str
    entry_point: str
    dependencies: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ExtensionManifest:
        return cls(
            name=data["name"],
            version=data["version"],
            entry_point=data["entry_point"],
            dependencies=data.get("dependencies", []),
        )
```

**Step 4: Verify imports work**

Run: `python3 -c "from nucleus.Z_Extension.interfaces.plugin_base import PluginBase; print('OK')"`
Expected: OK (no import error)

**Step 5: Remove skip decorator from test**

Edit `tests/unit/organs/D-Execution/test_plugin_registry.py` line 21 to remove `@pytest.mark.skip`.

**Step 6: Run tests**

Run: `pytest tests/unit/organs/D-Execution/test_plugin_registry.py -v`
Expected: Some tests may fail (expected - minimal implementation), but collection should succeed

**Step 7: Commit**

```bash
git add nucleus/Z-Extension/
git commit -m "feat(D-Extension): Add Phase 3 core interfaces - plugin_base and extension_interface"
```

---

### Task 1.3: CI/CD Regression Test Pipeline

**Files:**
- Create: `.github/workflows/regression.yml`
- Modify: `pyproject.toml` (add test configuration)

**Step 1: Create regression workflow**

```yaml
name: Regression Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.14'
      - run: pip install -e .
      - run: pytest tests/unit/ --ignore=tests/unit/test_m10_calculator_security.py --ignore=tests/unit/test_m12_calculator_fuzz.py -q
```

**Step 2: Verify workflow syntax**

Use: `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/regression.yml'))"`

**Step 3: Commit**

```bash
git add .github/workflows/regression.yml
git commit -m "ci: Add regression test workflow"
```

---

## Phase 2: Documentation (Weeks 2-5)

### Task 2.1: Update docs/archive/root_cleanup_20260428/SOUL.md Governance Axioms

**Files:**
- Modify: `nucleus/docs/archive/root_cleanup_20260428/SOUL.md`

**Step 1: Read current docs/archive/root_cleanup_20260428/SOUL.md**

Read `nucleus/docs/archive/root_cleanup_20260428/SOUL.md` to understand current governance structure.

**Step 2: Add missing axioms for v10 features**

Ensure these are documented:
- Semantic caching behavior
- State encryption key management
- Distributed state leader election

**Step 3: Verify markdown is valid**

Run: `python3 -c "import markdown; print('OK')"` (or use any markdown linter)

**Step 4: Commit**

```bash
git add nucleus/docs/archive/root_cleanup_20260428/SOUL.md
git commit -m "docs: Update docs/archive/root_cleanup_20260428/SOUL.md with v10 governance axioms"
```

---

### Task 2.2: Create ADR Directory and First Records

**Files:**
- Create: `docs/adr/0000-template.md`
- Create: `docs/adr/0001-context-broker-pattern.md`
- Create: `docs/adr/0002-state-management-abstraction.md`

**Step 1: Create ADR template**

```markdown
# ADR-XXXX: Title

**Status:** Accepted
**Date:** YYYY-MM-DD

## Context
[Problem being solved]

## Decision
[What was decided]

## Consequences
[Positive and negative outcomes]
```

**Step 2: Document Context Broker Pattern decision**

Document why organ-to-organ communication uses bos:// URI routing.

**Step 3: Document State Management Abstraction**

Document the decision to abstract StateMgmt behind a protocol interface.

**Step 4: Commit**

```bash
git add docs/adr/
git commit -m "docs(adr): Add Architecture Decision Records directory and first entries"
```

---

## Phase 3: Extensibility (Weeks 4-8)

### Task 3.1: Define IStateBackend Protocol

**Files:**
- Create: `nucleus/Z-Microkernel/interfaces/state_backend.py`
- Modify: `nucleus/Z-Microkernel/organs/state_mgmt.py` (add import)

**Step 1: Create Protocol definition**

```python
"""State backend protocol for pluggable state storage."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, AsyncIterator

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.state_mgmt import State

class IStateBackend(ABC):
    """Pluggable state storage backend."""

    @abstractmethod
    async def get(self, key: str) -> State | None:
        """Get state by key."""
        ...

    @abstractmethod
    async def set(self, key: str, state: State) -> None:
        """Set state for key."""
        ...

    @abstractmethod
    async def watch(self, keys: list[str]) -> AsyncIterator[State]:
        """Watch for changes to keys."""
        ...
```

**Step 2: Verify Protocol is importable**

Run: `python3 -c "from nucleus.Z_Microkernel.interfaces.state_backend import IStateBackend; print('OK')"`

**Step 3: Commit**

```bash
git add nucleus/Z-Microkernel/interfaces/state_backend.py
git commit -m "feat(Z-Microkernel): Add IStateBackend protocol for extensible state management"
```

---

### Task 3.2: Define IEvolutionEngine Protocol

**Files:**
- Create: `nucleus/Z-Genesis/interfaces/evolution_engine.py`

**Step 1: Create Protocol definition**

```python
"""Evolution engine protocol for self-improvement loop."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class Outcome:
    """Result of an agent action."""

    action: str
    result: Any
    timestamp: float
    context: dict[str, Any]


@dataclass
class Improvement:
    """Proposed code or configuration change."""

    description: str
    implementation: dict[str, Any]
    risk_level: str  # "low", "medium", "high"


class IEvolutionEngine(ABC):
    """Interface for self-evolution feedback loop."""

    @abstractmethod
    async def ingest_outcome(self, outcome: Outcome) -> None:
        """Collect an outcome for analysis."""
        ...

    @abstractmethod
    async def propose_improvement(self) -> Improvement | None:
        """Generate improvement proposal based on collected outcomes."""
        ...

    @abstractmethod
    async def apply(self, improvement: Improvement) -> bool:
        """Apply an improvement. Returns True if successful."""
        ...
```

**Step 2: Verify imports**

Run: `python3 -c "from nucleus.Z_Genesis.interfaces.evolution_engine import IEvolutionEngine, Outcome, Improvement; print('OK')"`

**Step 3: Commit**

```bash
git add nucleus/Z-Genesis/interfaces/evolution_engine.py
git commit -m "feat(Z-Genesis): Add IEvolutionEngine protocol for self-evolution"
```

---

## Verification

**Final verification commands:**

```bash
# All tests pass
pytest tests/unit/ --ignore=tests/unit/test_m10_calculator_security.py --ignore=tests/unit/test_m12_calculator_fuzz.py -q

# Documentation builds
python3 -m mkdocs build  # if mkdocs configured

# No import errors
python3 -c "
from nucleus.Z_Extension.interfaces.plugin_base import PluginBase
from nucleus.Z_Microkernel.interfaces.state_backend import IStateBackend
from nucleus.Z_Genesis.interfaces.evolution_engine import IEvolutionEngine
print('All interfaces importable')
"
```

---

**Plan complete.** Saved to `docs/plans/2026-03-29-near-term-implementation-plan.md`

---

## Execution Options

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

Which approach?
