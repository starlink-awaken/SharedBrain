---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260304-duplicate-components-resolution.md'
Tags:
- auto-metadata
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



# Duplicate Components Resolution

## Issue
The system currently has duplicate rule components:
- `nucleus/Z-Spore/dna/` (28 files) - claimed as SSOT
- `nucleus/Z-Core/L0-Genome/` (28 files) - claimed as readonly replica

According to Phase 1-3 verification, Z-Spore/dna should be the single source of truth (SSOT), and Z-Core/L0-Genome should be readonly.

## Resolution Plan
1. Create .readonly markers in L0-Genome
2. Update documentation to clarify the relationship
3. Verify sync process is working
