---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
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
