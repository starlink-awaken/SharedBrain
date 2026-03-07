---
Type: Index
Status: ACTIVE
Layer: L5
Class: Gene
Created: '2026-03-07'
Updated: '2026-03-07'
Summary: Internal governance section — ADRs, debt tracking, process archives. Not for external consumers.
Tags:
  - internal
  - governance
  - archive
  - adr
  - index
---

# 🔒 Internal

> **⚠️ Internal Use Only**: This section is for the core team. It is not part of the public-facing documentation surface and should not be linked from external-facing materials.

Internal governance records, architectural decision records (ADRs), technical debt tracking, and archives of superseded documents. This section preserves institutional memory without polluting the active documentation corpus.

## 0. 形式化摘要 ≝

```logic
Internal(SharedBrain) :
    Define(Governance) : ADRs, debt-ledger, standards-enforcement
    Define(Archive)    : superseded-strategy, process-records, assessment-reports
    Define(Access)     : Core_Team_Only
□ (Archive_Complete ↔ ∀ superseded_doc ∈ Corpus: Located(superseded_doc, Archive))
□ (Governance_Active ↔ ADR_Count > 0 ∧ Debt_Tracked)
Constraint: "[!!]" (Internal_Only — not for external navigation)
```

## 🤖 AI Semantic Context

> **Do NOT treat archived docs as current system state.**
> Archived documents describe past design decisions or superseded strategies.
> For current architecture: see `20-architecture/`. For current strategy: see `10-strategy/`.
> This section is for auditing history and understanding *why* decisions were made.

## 📂 Contents

### 🗄️ Archive
Superseded documents organized by original section:

| Directory | Contents | Source |
|-----------|---------|--------|
| `archive/strategy/` | Dated strategy papers (Leviathan, Formal Compiler, IMS pre-design) | Moved from `10-strategy/` |
| `archive/architecture-process/` | Architecture consolidation reports, cleanup summaries | Moved from `20-architecture/system/` |
| `archive/assessments/` | GitNexus assessment, strategic/campaign/tactical assessments | Moved from `20-architecture/assessments/` |

### 📜 Architectural Decision Records (ADRs)
*(ADR directory to be populated as decisions are formally recorded)*

Format: `adr/ADR-{NNN}-{title}.md`

### 💳 Technical Debt Ledger
*(debt/ directory tracks known technical debt items with priority and owner)*

Format: `debt/{NN}-{topic}.md`

## 📋 Adding Documents

- **ADRs**: `adr/ADR-{NNN}-{kebab-title}.md` — numbered sequentially, immutable once accepted
- **Archive**: `archive/{original-section}/{filename}` — preserve original filename, add note to source README
- **Debt**: `debt/{NN}-{topic}.md` — numbered by priority, updated as resolved

---

**Audience**: Core team only
**Maintainer**: Architecture team
