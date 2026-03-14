---
Type: Index
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Index of canonical standards governing naming, formatting, and structure in SharedBrain.
Tags:
- reference
- standards
- index
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(StandardsIndex) :
    Define(Goal)    : 为 SharedBrain 的命名、格式和结构标准提供统一入口
    Define(Scope)   : standards 子目录中的规范文档与检索导航
□ (Standards_Discoverable ↔ Contributors_can_find_the_canonical_rule_before_editing)
Constraint: "[!!] Standards indexes must point to canonical rules rather than transient preferences"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及命名、格式或结构规范时，先从本页进入对应标准文档。
>
> **使用时机**:
> 1. 编辑文档或新增文件前查规范时
> 2. 需要区分项目标准与临时约定时
>
> **禁止行为**:
> - 不要把团队临时偏好写成 canonical standard

# Standards

Canonical, machine-readable standards that govern how all SharedBrain documents are named, formatted, and structured.

## Contents

| File | Description |
|------|-------------|
| [`01-naming-convention.md`](01-naming-convention.md) | File naming rules — separators, casing, date formats, patterns by type |

## Authority

These standards are extracted from `nucleus/Z-Spore/archetypes/cells/law_09_document_standard.md` (the L2 Constitutional Document Standard, v1.2). The nucleus source is authoritative; files here are AI-readable summaries for fast lookup.
