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


# ADR-010 — Z-Spore Bootstrap `sys.path` Mutation Exception

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Layer** | nucleus/Z-Spore |
| **Scope** | `nucleus/Z-Spore/init/`, `nucleus/Z-Spore/engine/` |
| **Authority** | @Prime |
| **Supersedes** | — |
| **Related** | ADR-008 (layer-arrow enforcement), AGENTS.md P-2-02 |
## Decision

`sys.path.insert` calls are **permitted exclusively** in Z-Spore bootstrap files when
all three of the following conditions are met:

1. **Bootstrap necessity** — the call occurs before standard package resolution is
   available (process startup or subprocess launch without inherited `PYTHONPATH`).
2. **Z-Spore layer** — the file lives in `nucleus/Z-Spore/init/` or
   `nucleus/Z-Spore/engine/` (the genome layer, permitted to bootstrap the runtime).
3. **Path is computed, not hardcoded** — the path is derived from `__file__`, `os.getcwd()`,
   or an environment variable; never a literal filesystem path.

Any `sys.path.insert` outside of these files is a violation of P-2-02 and must be
removed.
## Enforcement

`tests/unit/nucleus/test_layer_enforcement.py` extends the static scanner to flag
`sys.path.insert` calls that appear **outside** the approved Z-Spore bootstrap files.

**Approved call-site fingerprints** (must not increase without ADR amendment):

```
nucleus/Z-Spore/init/base_membrane.py:57
nucleus/Z-Spore/init/base_membrane.py:59
nucleus/Z-Spore/engine/universal_worker.py:48
nucleus/Z-Spore/engine/universal_worker.py:50
nucleus/Z-Spore/engine/agent_daemon_base.py:115
```
*Approved: Wave 11 — ADR-010*
