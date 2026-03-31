---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Active resolution plan for duplicate rule and component surfaces in SharedBrain B-OS.
Tags:
- implementation
- cleanup
- components
- consolidation
---

## 0. 形式化摘要 ≝

```logic
Document(DuplicateComponentsResolution) :
    Define(Goal)    : 收敛重复组件与重复规则面，降低实现歧义与维护成本
    Define(Scope)   : duplicate rules、duplicate components 与 consolidation 路线
□ (Resolution_Path_Clear ↔ Contributors_can_identify_what_should_be_merged_or_removed)
Constraint: "[!!] Resolution plans must preserve canonical sources while removing duplicates"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及重复组件、重复规则或 consolidation 时，应参考本页。
>
> **使用时机**:
> 1. 审视 duplicate surfaces 时
> 2. 规划 merge/remove 的收敛步骤时
>
> **禁止行为**:
> - 不要为消除重复而破坏单一权威源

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
