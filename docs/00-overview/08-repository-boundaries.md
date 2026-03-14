---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L1
Summary: Repository boundary rules separating product runtime code from local tool state and ephemeral files.
---

## 0. 形式化摘要 ≝

```logic
Document(RepositoryBoundaries) :
    Define(Goal)    : 说明哪些目录属于产品运行时，哪些属于本地 agent / 工具状态
    Define(Scope)   : 顶层目录、隐藏目录白名单、贡献者忽略项
□ (Boundary_Clear ↔ Contributors_do_not_mix_tool_state_with_runtime_code)
Constraint: "[!!] Hidden tool directories are not canonical runtime modules unless docs explicitly promote them"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及根目录结构、隐藏目录或外部 agent 目录时，先用本页判断边界。
>
> **使用时机**:
> 1. 新贡献者区分产品代码与工作流状态目录时
> 2. AI agent 需要决定哪些目录可忽略时
>
> **禁止行为**:
> - 不要把 `.claude/`、`.plan/` 等目录当成核心产品模块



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
