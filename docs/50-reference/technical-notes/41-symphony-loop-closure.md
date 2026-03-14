---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Technical note on closing the Symphony loop with structural merge and @Devil integration.
Tags:
- reference
- symphony
- loop-closure
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(SymphonyLoopClosure) :
    Define(Goal)    : 描述 Symphony 协议从文档 polishing 到代码落地的闭环补全
    Define(Scope)   : structural merge、@Devil 集成与从 staging 到 master 的过渡
□ (Loop_Closure_Clear ↔ Readers_can_explain_how_symphony_results_become_runtime_changes)
Constraint: "[!!] Closure notes must distinguish governance stages from actual merge automation guarantees"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 Symphony 闭环、结构合并或治理到代码的落地桥接时，参考本页。
>
> **使用时机**:
> 1. 讨论 staging→master 收口机制时
> 2. 解释 @Devil 在结构闭环中的角色时
>
> **禁止行为**:
> - 不要把闭环提案表述成完全自动、无人工判断的流程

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
