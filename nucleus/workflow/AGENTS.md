# nucleus/workflow — Workflow Layer (L2)

```yaml
Type: AGENTS
Status: ACTIVE
Version: 1.0.0
Owner: "@Forge"
Layer: L2
Authority: 4
Summary: >
  Canonical workflow orchestration subsystem.
  conductor/phase_plan.py and conductor/cycle_runner.py are thin re-export facades pointing here.
```

## Purpose

`nucleus/workflow/` is the **single source of truth** for all workflow, phase management, and cycle execution Python code.

## Canonical Modules

| Module | Description |
|--------|-------------|
| `phase_manager.py` | PhaseStatus, Milestone, ProjectPhase, PhaseManager, WorkstreamSpec, GateCriteria, PhasePlan |
| `cycle_runner.py` | CycleRunner, GateReviewResult, get_cycle_runner (orchestrates full B-OS execution cycle) |
| `workflow_engine.py` | FullCycleWorkflow engine |

## Architecture Rules

1. **No imports from `conductor.*`** — workflow imports from `nucleus.workflow.*` and `nucleus.governance.*` only
2. **conductor/*.py are facades** — they re-export from here; delete them when consolidation is complete
3. **Authority=4** — all changes require forge review
4. **`__all__` required** — every module must define `__all__`
5. **`from __future__ import annotations`** — required at top of every file

## Exported Symbols (via `__init__.py`)

- **Phase**: `PhaseStatus`, `Milestone`, `ProjectPhase`, `PhaseManager`
- **Conductor**: `WorkstreamStatus`, `WorkstreamSpec`, `GateCriteria`, `PhasePlan`
- **Cycle**: `CycleRunner`, `GateReviewResult`, `get_cycle_runner`
