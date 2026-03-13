---
Authority: docs/AGENTS.md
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
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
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



# Repository Boundaries and Ignore List

This document explains which top-level directories are part of the B-OS product/runtime
model and which ones are local tool state, external agent integrations, or machine-local
artifacts that contributors may safely ignore.

---

## Boundary Classes

### Core Runtime

Product and runtime code belongs here:

- `nucleus/`
- `organs/`
- `bin/`
- `config/`
- `data/`
- `tests/`
- `deployment/`
- `demos/`

### Governance and Documentation

Project guidance and design truth live here:

- `docs/`
- `SOUL.md`
- `AGENTS.md`
- `README.md`
- `conductor/`

### Local / External Agent Workflow State

These directories are not canonical product modules. They usually store local configuration,
agent prompts, session state, generated planning files, or external tool integration assets.

| Path | Classification | What it contains | Safe default |
|---|---|---|---|
| `.agent/` | local/external agent assets | agent personas, prompts, shared helper assets | Ignore unless working on agent workflow integration |
| `.claude/` | external tool config | Claude-local settings | Ignore |
| `.gemini/` | external tool config | Gemini CLI context and settings | Ignore unless debugging Gemini workflow |
| `.kiro/` | external tool workflow/spec state | Kiro governance specs and design artifacts | Treat as workflow evidence, not runtime |
| `.omc/` | local session state | project memory, sessions, replay/checkpoint files | Ignore |
| `.plan/` | local planning state | plan scratchpads and task notes | Ignore |
| `.serena/` | tool integration state | Serena project config, cache, memories | Ignore unless maintaining Serena integration |
| `.sisyphus/` | local planning/evidence state | debt plans, evidence artifacts | Ignore unless reviewing historical workflow output |
| `.crush/` | external/local workflow assets | command/init/log folders for local tooling | Ignore |

### Machine-local / Ephemeral Runtime State

These are generated or environment-specific and should not be treated as architecture layers:

| Path | Classification | What it contains | Safe default |
|---|---|---|---|
| `.runtime/` | generated runtime state | pid files, temp data, workspaces, locks | Do not treat as source code |
| `.benchmarks/` | generated benchmark workspace | benchmark artifacts | Ignore |
| `.venv/` | local Python environment | interpreter and installed packages | Ignore |
| `.pytest_cache/` | test cache | pytest cache data | Ignore |
| `.ruff_cache/` | lint cache | Ruff cache files | Ignore |
| `.hypothesis/` | test data cache | Hypothesis example database | Ignore |
| `logs/` | generated runtime logs | daemon and operation logs | Read only when debugging |
| `tmp/`, `tmp_*` | temporary workspaces | scratch data and test artifacts | Ignore unless debugging a specific run |
| `__pycache__/` | Python bytecode cache | `.pyc` outputs | Ignore |

---

## Contributor Rules

1. New runtime or product code goes into `nucleus/`, `organs/`, `bin/`, or `config/`.
2. Do not add canonical architecture modules under hidden top-level tool directories.
3. References to hidden tool directories in reports or plans should be read as workflow
   context or historical evidence, not as system runtime boundaries.
4. If a hidden directory must become product-significant, promote it explicitly through
   `AGENTS.md`, onboarding docs, and architecture docs before relying on it.

---

## What External Agents May Ignore

If you are onboarding a generic coding agent, it can usually ignore the following unless a
task explicitly targets them:

- `.agent/`
- `.claude/`
- `.gemini/`
- `.kiro/`
- `.omc/`
- `.plan/`
- `.serena/`
- `.sisyphus/`
- `.crush/`
- `.runtime/`
- `.benchmarks/`
- `.venv/`
- `.pytest_cache/`
- `.ruff_cache/`
- `.hypothesis/`
- `logs/`
- `tmp/`
- `tmp_*`

The canonical onboarding path remains:

1. `SOUL.md`
2. `AGENTS.md`
3. `README.md`
4. Relevant directory-level `AGENTS.md`
