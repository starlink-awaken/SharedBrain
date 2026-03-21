---
Type: Index
Status: ACTIVE
Layer: L1
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-07'
Summary: Strategy section index — active roadmap and forward-looking vision for SharedBrain B-OS
Tags:
  - strategy
  - roadmap
  - vision
  - index
Authority: docs/AGENTS.md
---

# 🎯 Strategy

## 0. 形式化摘要 ≝

```logic
Strategy(SharedBrain) :
    Define(Vision)      : [07-product-vision]         -- North Star + value proposition
    Define(Active)      : [12-product-roadmap]        -- living milestone plan M1-M8
    Define(PRD)         : [11-product-requirements]   -- 25 user stories + acceptance criteria
    Define(Ops)         : [13-operations-strategy]    -- deployment / monitoring / runbooks
    Define(Resolution)  : [14-committee-resolution]   -- formal committee decisions (CR-001~005)
    Define(Archive)     : [90-internal/archive/strategy/] -- historical strategy papers
□ (Strategy_Complete ↔ Vision_Defined ∧ Active_Roadmap_Exists ∧ PRD_Defined ∧ Ops_Defined ∧ Archive_Preserved)
Constraint: "[!]" (Single_Source_Of_Truth)
```

## 🤖 AI Semantic Context

> This section contains **forward-looking, decision-level** documents.
> Read `12-product-roadmap.md` for current milestones (M1–M8) and priorities.
> Read `14-committee-resolution.md` for formal architectural and strategic decisions (CR-001~005).
> Historical strategy papers (dated YYYYMMDD-*) are archived in `90-internal/archive/strategy/`.

## 📂 Active Documents

| File | Type | Purpose | Status |
|------|------|---------|--------|
| [10-evolution-roadmap-2026.md](10-evolution-roadmap-2026.md) | State | Legacy B-OS evolution milestones (Phase 1–5 completed) | 📦 SUPERSEDED |
| [11-product-requirements.md](11-product-requirements.md) | PRD | 产品需求文档 — 25条用户故事 + 完整功能规格 + 意识转移状态机 | ✅ ACTIVE |
| [12-product-roadmap.md](12-product-roadmap.md) | Roadmap | 产品路线图 2026-2027 — M1-M8里程碑 + 优先级矩阵 + 风险登记 | ✅ ACTIVE |
| [13-operations-strategy.md](13-operations-strategy.md) | Ops | 运营策略 — 部署/监控/备份/Runbook/Vital Signs Dashboard | ✅ ACTIVE |
| [14-committee-resolution.md](14-committee-resolution.md) | Resolution | 虚拟产品委员会决议 — CR-001~005 + Epoch Gamma 宣告条件 | ✅ ACTIVE |

## 📦 Archived Strategy Papers

Historical and dated strategy papers have been moved to preserve lineage without polluting active navigation:

| File | Topic | Archive Path |
|------|-------|-------------|
| 20260301-leviathan-omni-evolution.md | Omni-Evolution master plan (Grand Arterial Loop, Total Phagocytosis) | `90-internal/archive/strategy/` |
| 20260302-formal-semantic-compiler.md | Formal semantic compiler (.hifi format) design | `90-internal/archive/strategy/` |
| 20260302-intent-metabolism-system.md | IMS architecture proposal (pre-implementation) | `90-internal/archive/strategy/` |
| [2026-03-10-architecture-convergence.md](2026-03-10-architecture-convergence.md) | Architecture convergence planning | Local |
| [2026-03-10-codex-agent-setup.md](2026-03-10-codex-agent-setup.md) | Codex agent setup and configuration | Local |
| [2026-03-10-technical-debt-remediation.md](2026-03-10-technical-debt-remediation.md) | Technical debt remediation plan | Local |

> **Note:** The IMS architecture was subsequently implemented; see `docs/20-architecture/22-intent-metabolism-system.md` for the current authoritative design.

## 📋 Document Standards for This Section

- **State docs** (active roadmaps): numbered prefix `NN-topic.md`, no date — versioned via git
- **Process docs** (strategy sessions, proposals): dated prefix `YYYYMMDD-topic.md` → archive after superseded
- All documents must include frontmatter with `Type`, `Status`, `Layer`, and `Summary`

---

**Audience**: Decision-makers, product owners, principal engineers
**Maintainer**: Architecture team
