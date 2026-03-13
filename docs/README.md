---
Type: Index
Status: ACTIVE
Layer: L1
Class: Gene
Created: '2026-03-07'
Updated: '2026-03-07'
Summary: SharedBrain B-OS documentation master index — 8 sections, 3 doc types, layered information architecture
Tags:
  - index
  - navigation
  - master
  - documentation
Authority: docs/AGENTS.md
---

# 📚 SharedBrain B-OS Documentation

## 0. 形式化摘要 ≝

```logic
Documentation(SharedBrain_BOS) :
    Define(DocTypes)   : {State, Reference, Process, Internal}
    Define(Sections)   : {00, 10, 20, 25, 30, 40, 50, 60, 90}
    Define(Hierarchy)  : L1(Overview) → L2(Strategy+Architecture) → L3(Implementation+Ops) → L4(Reference) → L5(Internal)
□ (Navigation_Complete ↔ ∀ doc ∈ Corpus: ∃ section ∈ Sections: Located(doc, section))
□ (SSOT_Enforced ↔ ∀ fact ∈ System: ∃! canonical_doc: Authoritative(fact, canonical_doc))
Constraint: "[!!]" (Single_Source_Of_Truth + Hierarchical_Accessibility)
```

## 🤖 AI Semantic Context

> **Navigation Protocol for AI Agents:**
>
> 1. **Start here** for any documentation task — this index is the single entry point
> 2. **State docs** (architecture, API) are authoritative and must be consulted before implementation
> 3. **Process docs** (dated YYYYMMDD-*) are historical — do not treat as current spec
> 4. **`90-internal/`** is not for external consumers — skip unless explicitly asked
> 5. When in doubt about system behavior: `20-architecture/` > `25-implementation/active/` > code
> 6. The `10-strategy/10-evolution-roadmap-2026.md` defines current priorities

## 📂 Sections

| # | Directory | Purpose | Doc Type | Primary Audience |
|---|-----------|---------|----------|-----------------|
| 00 | [00-overview/](00-overview/) | Product intro, quick-start, contributing | Reference | All |
| 10 | [10-strategy/](10-strategy/) | Vision, roadmap, strategic decisions | State | Decision-makers, Architects |
| 20 | [20-architecture/](20-architecture/) | System design, ADRs, RFCs, whitepapers | State | Architects, Senior Engineers |
| 25 | [25-implementation/](25-implementation/) | Active/completed projects, task plans | Process | Engineering teams |
| 30 | [30-user-guides/](30-user-guides/) | Operator manuals, Holo-Swarm usage | Reference | Masters, Architects, Avatars |
| 40 | [40-operations/](40-operations/) | Deployment, monitoring, troubleshooting | Reference | SRE, DevOps |
| 50 | [50-reference/](50-reference/) | Standards, whitepapers, deep-dives | Reference | All developers |
| 60 | [60-api/](60-api/) | API reference, capabilities catalog | State | All developers |
| 90 | [90-internal/](90-internal/) | Governance, ADRs, archives, debt | Internal | Core team only |

## 📋 Document Types

| Type | Definition | Sync Required | Examples |
|------|-----------|--------------|---------|
| **State** | Current system state — must stay accurate as system evolves | ✅ Yes | `20-architecture/*.md`, `60-api/*.md`, active roadmap |
| **Reference** | Stable technical reference — rarely changes | ⚠️ On major change | Standards, whitepapers, manuals |
| **Process** | Historical records — snapshots of work done | ❌ No | Implementation reports, dated papers (YYYYMMDD-*) |
| **Internal** | Internal governance, debt tracking, archives | 🔒 Internal only | ADRs, debt ledger, archive/ |

## 🗂️ Section Details

### [00-overview/](00-overview/) — Entry Point
Product overview, quick-start guide, contributing guidelines. The canonical first stop for any new team member or agent.

### [10-strategy/](10-strategy/) — Why & What
Active evolution roadmap (M1–M4 milestones). Strategic decisions that shape the system direction.
→ **Key file**: [`10-evolution-roadmap-2026.md`](10-strategy/10-evolution-roadmap-2026.md)

### [20-architecture/](20-architecture/) — How It's Designed
Authoritative system architecture docs: B-OS layers, subsystems (IMS, CIP, APL, Universal Synapse), RFCs, ADRs, and **standardized protocols** (`protocols/`).
→ **Key file**: [`21-b-os-architecture.md`](20-architecture/21-b-os-architecture.md)

### [25-implementation/](25-implementation/) — How It's Executed
Active and completed implementation projects. Use `active/` to find in-progress work; `milestones/` for executive task plans and historical reference.

### [30-user-guides/](30-user-guides/) — How to Use
Operator and Holo-Swarm manuals for Masters, Architects, and Avatar roles.

### [40-operations/](40-operations/) — How to Run
Deployment guides, bootstrap usage, health checks, troubleshooting runbooks.

### [50-reference/](50-reference/) — Deep Reference
Naming conventions, technical standards, whitepapers. Stable material that supports all other sections.
→ **Key file**: [`standards/01-naming-convention.md`](50-reference/standards/01-naming-convention.md)

### [60-api/](60-api/) — API Contract
B-OS capabilities catalog and NKS API reference. These are contractual — breaking changes require RFC.

### [90-internal/](90-internal/) — Internal Only
Governance records, architectural decision records (ADRs), technical debt ledger, and archives of superseded docs. Not intended for external consumers.

## 🔗 Quick Links

| Goal | Document |
|------|---------|
| Understand B-OS | [01-product-overview.md](00-overview/01-product-overview.md) |
| Get started in 5 min | [02-quick-start.md](00-overview/02-quick-start.md) |
| Current roadmap | [10-evolution-roadmap-2026.md](10-strategy/10-evolution-roadmap-2026.md) |
| System architecture | [21-b-os-architecture.md](20-architecture/21-b-os-architecture.md) |
| API reference | [60-api/nks-api-reference.md](60-api/nks-api-reference.md) |
| Naming standards | [50-reference/standards/01-naming-convention.md](50-reference/standards/01-naming-convention.md) |
| Contributing | [00-overview/03-contributing.md](00-overview/03-contributing.md) |

---

**Maintainer**: Architecture team
**Last reviewed**: 2026-03-07

---

## 🌐 Documentation Language Policy

All **user-facing documentation** in this repository is written in **English**.
This includes all files under `docs/`, the root `README.md`, `CHANGELOG.md`,
`CONTRIBUTING.md`, and any public-facing guides.

Internal developer notes, inline code comments, and retrospective process
documents (e.g., files under `docs/90-internal/`) may contain Chinese
annotations where the original author wrote in Chinese. New contributions must
use English for all documentation outside `docs/90-internal/`.

| Context | Language requirement |
|---------|---------------------|
| User guides, API docs, architecture docs | **English only** |
| Code comments (`# …`) | English preferred; Chinese permitted |
| `docs/90-internal/` process notes | English preferred; Chinese permitted |
| Commit messages | **English only** |
