---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Migration plan for moving SharedBrain from path hacks to namespace-based imports.
Tags:
- implementation
- core-evolution
- migration
- imports
---

## 0. 形式化摘要 ≝

```logic
Document(CoreEvolutionMigrationPlan) :
    Define(Goal)    : 规划从 path hacks 迁移到 namespace imports 的实施路线
    Define(Scope)   : 迁移步骤、阶段门禁、兼容性策略与风险控制
□ (Migration_Plan_Clear ↔ Contributors_can_execute_the_transition_without_ambiguous_dependency_breaks)
Constraint: "[!!] Migration plans must make sequencing, compatibility windows, and rollback boundaries explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及导入迁移、兼容窗口或渐进式切换时，参考本页。
>
> **使用时机**:
> 1. 制定或审视 migration steps 时
> 2. 评估从 path hacks 到 namespace imports 的风险时
>
> **禁止行为**:
> - 不要把迁移计划写成无顺序、无回退边界的抽象意图

# SharedBrain B-OS Migration Plan: From Path Hacks to Namespaces

## Phase 1: Preparation (Current)
1. Rename `bos` CLI script to `bos_cli` (Done).
2. Create `bos/` namespace directory structure (Done).
3. Implement `bos.nucleus.microkernel.base_membrane` with dual-mode support (Done).

## Phase 2: Nucleus Migration
1. Move `nucleus/Z-Spore` to `bos/nucleus/spore`.
2. Move `nucleus/Z-Core` to `bos/nucleus/core`.
3. Move `nucleus/Z-Microkernel` to `bos/nucleus/microkernel`.
4. Update all internal imports in `bos/nucleus` to use absolute `bos.nucleus` paths.

## Phase 3: Organ Migration
1. Move `organs/D-<Domain>` to `bos/organs/<domain>`.
2. Update Organ controllers to inherit from the new `BaseMembrane`.
3. Implement `HolographicRegistry` to scan `bos.organs` and map `bos://` URIs.

## Phase 4: Cleanup
1. Remove all `sys.path.insert(0, BOS_ROOT)` from codebase.
2. Remove `LegacyLoader` and fallback logic in `BaseMembrane`.
3. Update `pyproject.toml` to include `bos` as a package.

## Phase 5: Verification
1. Run `pytest` on all migrated components.
2. Verify `bos://` routing via `bos_cli status`.
