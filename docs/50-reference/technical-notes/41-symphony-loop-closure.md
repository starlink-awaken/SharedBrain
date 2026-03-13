---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 41-symphony-loop-closure.md'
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



# Symphony Loop Closure: Structural Merger & @Devil Integration

## 1. The Missing Link
Current Symphony Protocol (v2.0) stops at "Polishing" documents. The physical code transition from Staging to Master is manual or loosely defined.

## 2. Integration Design

### 2.1 The @Devil Interrogator (L3 Cognitive)
- **Trigger**: Post-Phase 3 completion.
- **Input**: `SandboxDiff` metadata and `diff.patch`.
- **Instruction**: "Critique these changes against Rule-A (Symmetry) and Security Axioms. Be ruthless. Identify logical overlaps with other parallel chains."
- **Outcome**: `APPROVE` or `REJECT`.

### 2.2 The Structural Merger (L2 Execution)
- **Role**: A specialized organ in `D-Execution`.
- **Capabilities**:
  - `aggregate_patches(task_id)`: Collects all diffs from staging.
  - `detect_conflicts()`: Identifies line-level or logical overlaps.
  - `apply_to_master()`: Atomic git-based merge or direct file patching with rollback support.

## 3. Protocol Update (Phase 4.5: Convergence)
Add a "Convergence" gate between Polishing and Final Archival.
- **Action**: `@Devil` audit -> `StructuralMerger` execution -> `Z-Microkernel` state update.

## 4. Implementation Priority
P0: Implement `StructuralMerger` based on Python's `patch` or `git` commands to ensure execution safety.
