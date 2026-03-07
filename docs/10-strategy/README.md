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
    Define(Active)   : [10-evolution-roadmap-2026]  -- living milestone plan
    Define(Archive)  : [90-internal/archive/strategy/] -- historical strategy papers
□ (Strategy_Complete ↔ Active_Roadmap_Exists ∧ Archive_Preserved)
Constraint: "[!]" (Single_Source_Of_Truth)
```

## 🤖 AI Semantic Context

> This section contains **forward-looking, decision-level** documents.
> Read `10-evolution-roadmap-2026.md` for current milestones and priorities.
> Historical strategy papers (dated YYYYMMDD-*) are archived in `90-internal/archive/strategy/`.

## 📂 Active Documents

| File | Type | Purpose | Status |
|------|------|---------|--------|
| [10-evolution-roadmap-2026.md](10-evolution-roadmap-2026.md) | State | Active B-OS evolution milestones (M1–M4) | ✅ ACTIVE |
| [11-product-requirements.md](11-product-requirements.md) | PRD | 产品需求文档 — 25条用户故事 + 完整功能规格 | ✅ ACTIVE |
| [12-product-roadmap.md](12-product-roadmap.md) | Roadmap | 产品路线图 2026-2027 — M6-M13里程碑 + 优先级矩阵 | ✅ ACTIVE |
| [13-operations-strategy.md](13-operations-strategy.md) | Ops | 运营策略 — 部署/监控/备份/安全/增长 | ✅ ACTIVE |

## 📦 Archived Strategy Papers

Historical and dated strategy papers have been moved to preserve lineage without polluting active navigation:

| File | Topic | Archive Path |
|------|-------|-------------|
| 20260301-leviathan-omni-evolution.md | Omni-Evolution master plan (Grand Arterial Loop, Total Phagocytosis) | `90-internal/archive/strategy/` |
| 20260302-formal-semantic-compiler.md | Formal semantic compiler (.hifi format) design | `90-internal/archive/strategy/` |
| 20260302-intent-metabolism-system.md | IMS architecture proposal (pre-implementation) | `90-internal/archive/strategy/` |

> **Note:** The IMS architecture was subsequently implemented; see `docs/20-architecture/22-intent-metabolism-system.md` for the current authoritative design.

## 📋 Document Standards for This Section

- **State docs** (active roadmaps): numbered prefix `NN-topic.md`, no date — versioned via git
- **Process docs** (strategy sessions, proposals): dated prefix `YYYYMMDD-topic.md` → archive after superseded
- All documents must include frontmatter with `Type`, `Status`, `Layer`, and `Summary`

---

**Audience**: Decision-makers, product owners, principal engineers
**Maintainer**: Architecture team
