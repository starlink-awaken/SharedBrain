---
Type: Plan
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Summary: Technical debt remediation plan for architecture, documentation, and runtime boundary alignment.
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(TechnicalDebtRemediationPlan) :
    Define(Goal)    : 规划治理漂移、打包歧义与边界扩散造成的技术债收敛路径
    Define(Scope)   : architecture、documentation、runtime boundary alignment 的 debt register 与修复顺序
□ (Debt_Plan_Clear ↔ Readers_can_map_each_debt_item_to_a_remediation_path)
Constraint: "[!!] Debt remediation plans must prioritize verifiable reductions in maintenance drag over abstract cleanliness"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及技术债登记、修复优先级或边界一致性整改时，参考本页。
>
> **使用时机**:
> 1. 制定 remediation 顺序时
> 2. 需要把技术债与具体修复路径对应起来时
>
> **禁止行为**:
> - 不要把 debt plan 写成没有优先级和落地路径的泛化愿景


# SharedBrain B-OS Technical Debt Remediation Plan

**Date:** 2026-03-10  
**Scope:** Architecture/documentation/runtime boundary alignment  
**Objective:** Reduce maintenance drag caused by governance drift, packaging ambiguity, and top-level boundary sprawl.
## Debt Register

### TD-016: Python version policy drift

**Symptoms**
- `AGENTS.md` requires Python `>=3.13`
- `README.md` requires Python `>=3.13`
- `pyproject.toml` still declares `>=3.10`
- Tooling targets (`black`, `ruff`, `mypy`) still point to 3.10-era compatibility

**Impact**
- Contributors get contradictory environment expectations
- Lint/type/test behavior can diverge across machines
- CI and packaging policy become unreliable

**Target state**
- One authoritative Python version policy
- Docs, CI, lint, type-checking, packaging all aligned to the same baseline

**Remediation**
1. Decide whether the real baseline is `3.13+` or `3.10+`
2. Update `pyproject.toml` to match
3. Update formatter/linter/type-checker target versions
4. Update all docs that mention Python versions
5. Add a CI check to fail on version policy drift
### TD-018: `conductor/` boundary drift

**Symptoms**
- Root rules declare `conductor/` documentation-only
- `conductor/AGENTS.md` also positions it as a doc/config layer
- actual repo contains executable Python under `conductor/arena/`

**Impact**
- SSOT is broken
- humans and agents will make wrong placement decisions
- future governance checks will either lie or become noisy

**Target state**
- `conductor/` has one clearly documented boundary

**Remediation**
1. Decide whether `conductor/arena/` belongs in:
   - `conductor/` as sanctioned executable support code
   - `organs/D-Governance/`
   - `bin/devtools/`
2. Update all docs to match the chosen boundary
3. Add a repo rule preventing future undocumented boundary creep
4. 2026-03-10 phase-1 progress: root/conductor navigators now describe `conductor/` truthfully as docs-first plus limited support code
5. 2026-03-10 phase-2 progress: `conductor/arena/arena.py` was reduced to a compatibility shim and the formal implementation moved to `organs/D-Execution/organs/arena_harness.py`
## Phased Execution

### Week 1
- Resolve Python version policy
- Decide packaging model
- Fix invalid packaging metadata and entrypoint assumptions

### Week 2
- Resolve `conductor/` boundary
- Update root and domain governance docs
- Add drift checks for core architecture assertions

### Week 3
- Inventory top-level auxiliary directories
- Propose consolidation/move/ignore rules
- Update onboarding and root navigation docs

---

## Acceptance Criteria

- Python version is stated identically across governance, docs, and build config
- `pyproject.toml` reflects the actual runtime/distribution model
- `conductor/` has a single truthful contract
- top-level root layout has a documented boundary model
- CI contains at least one drift check for metadata/governance mismatch
