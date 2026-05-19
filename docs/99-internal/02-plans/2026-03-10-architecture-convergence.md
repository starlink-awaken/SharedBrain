---
Type: Plan
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Summary: Proposal for converging SharedBrain governance, packaging, and repository boundaries around runtime reality.
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureConvergencePlan) :
    Define(Goal)    : 规划治理、打包结构与仓库边界向真实运行时状态收敛的方案
    Define(Scope)   : runtime policy、repository boundaries、packaging 与一致性治理
□ (Convergence_Plan_Clear ↔ Readers_can_trace_how_repo_structure_should_match_runtime_truth)
Constraint: "[!!] Convergence plans must connect architectural ideals to verifiable repository and runtime realities"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 architecture convergence、边界收敛或 packaging truth 时，参考本页。
>
> **使用时机**:
> 1. 评估治理、包结构与运行时现实是否一致时
> 2. 设计收敛路线而非局部修补时
>
> **禁止行为**:
> - 不要把收敛提案中的目标状态误写为当前已完全实现


# SharedBrain B-OS Architecture Convergence Proposal

**Date:** 2026-03-10  
**Theme:** Converge governance, packaging, and repository boundaries around actual runtime reality.
## Convergence Goals

1. **One truth for runtime policy**
   Python version, startup assumptions, and execution model should not vary by file.

2. **One truth for repository boundaries**
   A directory should not be simultaneously “docs-only” and “contains executable code.”

3. **One truth for distribution model**
   Either this is a source-run platform or an installable distribution. It cannot stay ambiguously both.

4. **One truth for top-level layout**
   Product code, tooling, and local agent state must be distinguishable at a glance.
### Decision B: Reclassify `conductor/`

**Recommendation**
- Either:
  - move executable arena logic out of `conductor/`, or
  - formally redefine `conductor/` as “orchestration docs + support code”

**Preferred option**
- Move executable logic to a runtime/tooling layer and keep `conductor/` docs-first.

**Why**
- Current governance language strongly implies doc-only.
- Preserving that boundary keeps the mental model cleaner.
## Concrete Refactor Path

### Phase 1: Metadata alignment
- update Python version policy everywhere
- align formatter/linter/type-check targets
- simplify or correct `pyproject.toml`

### Phase 2: Boundary alignment
- resolve `conductor/` truth
- update root navigator and related AGENTS docs
- add a boundary glossary to onboarding docs
- 2026-03-10 progress: navigators and AGENTS docs reclassified `conductor/` as docs-first with limited support code
- 2026-03-10 progress: `conductor/arena/` was physically downgraded to a compatibility layer; formal arena harness ownership moved under `organs/D-Execution/`

### Phase 3: Root simplification
- classify hidden top-level directories
- move optional/local workflow state behind clearer conventions where feasible
- reduce what a newcomer needs to care about on day one
- 2026-03-10 progress: root navigation and onboarding docs now classify hidden tool directories as local/external agent workflow state rather than product modules
## Expected Benefits

- lower onboarding time
- less agent confusion
- fewer CI/environment mismatches
- cleaner future governance
- lower long-term maintenance cost without losing architectural power
