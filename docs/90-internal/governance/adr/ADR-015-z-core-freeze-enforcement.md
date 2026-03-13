---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Authority: docs/AGENTS.md
Updated: '2026-03-13'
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



# ADR-015: Z-Core Freeze Enforcement

**Status**: ACTIVE
**Date**: 2026-03-12
**Author**: P8 Audit Team

## Context
Z-Core has accumulated 28 commits despite a declared zero-tolerance policy
("No Z-Core edits without RFC + @Prime approval"). The pre-commit hook in
`.git/hooks/pre-commit` now enforces this at commit time.

## Decision
- All Z-Core edits are BLOCKED by pre-commit hook
- Exception: commits with `RFC-NNN:` in message (manual bypass via --no-verify requires @Prime)
- Technical debt: 28 historical violations are acknowledged; future edits require formal RFC

## Consequences
- Architecture score improvement: removes ongoing governance breach
- Z-Core stability guaranteed going forward
- New features requiring Z-Core changes must go through RFC process first
