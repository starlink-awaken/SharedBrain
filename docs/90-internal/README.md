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
Authority: docs/AGENTS.md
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

## 📖 Quick Start

- **New to this section?** Read `ORGANIZATION_GUIDE.md` for complete organization rules
- **Looking for recent work?** Check `reports/` directory
- **Need historical context?** Browse `archive/` by category
- **Want to add documents?** Follow the guide in `ORGANIZATION_GUIDE.md`

## 📂 Contents

### 📊 Reports (reports/)
Project completion reports and implementation summaries organized by date and task:

| Directory | Contents | Date |
|-----------|---------|------|
| `reports/2026-03-07-file-management/` | File management architecture implementation (5 phases) | 2026-03-07 |
| `reports/2026-03-07-cleanup/` | Code cleanup and compatibility layer removal | 2026-03-07 |

**Naming Convention**: `reports/YYYY-MM-DD-{task-name}/{NN}-{report-name}.md`

### 📋 Plans (plans/)
Planning documents and execution strategies:

| File | Description | Date |
|------|-------------|------|
| `plans/2026-03-07-final-cleanup-plan.md` | Final cleanup plan for compatibility layers and migrations | 2026-03-07 |

**Naming Convention**: `plans/YYYY-MM-DD-{plan-name}.md`

### 🗄️ Archive (archive/)
Superseded documents and historical records:

| Directory | Contents | Source |
|-----------|---------|--------|
| `archive/strategy/` | Dated strategy papers (Leviathan, Formal Compiler, IMS pre-design) | Moved from `10-strategy/` |
| `archive/architecture-process/` | Architecture consolidation reports, cleanup summaries | Moved from `20-architecture/system/` |
| `archive/assessments/` | GitNexus assessment, strategic/campaign/tactical assessments | Moved from `20-architecture/assessments/` |
| `archive/path-references-to-update.md` | Historical path reference analysis | Phase 3 artifact |

### 📜 Architectural Decision Records (ADRs)
*(ADR directory to be populated as decisions are formally recorded)*

Format: `adr/ADR-{NNN}-{title}.md`

### 💳 Technical Debt Ledger (debt/)
*(debt/ directory tracks known technical debt items with priority and owner)*

Format: `debt/{NN}-{topic}.md`

### 🏛️ Governance (governance/)
Governance policies and standards

## 📋 Document Organization Rules

### Reports
- **Location**: `reports/YYYY-MM-DD-{task-name}/`
- **Naming**: `{NN}-{descriptive-name}.md` (numbered sequentially within task)
- **Language**: Use `-zh` suffix for Chinese documents
- **Examples**:
  - `reports/2026-03-07-file-management/01-implementation-report.md`
  - `reports/2026-03-07-cleanup/03-compatibility-cleanup.md`
  - `reports/2026-03-07-cleanup/04-cleanup-completion-notice-zh.md`

### Plans
- **Location**: `plans/`
- **Naming**: `YYYY-MM-DD-{plan-name}.md`
- **Examples**:
  - `plans/2026-03-07-final-cleanup-plan.md`

### Archive
- **Location**: `archive/{original-section}/`
- **Naming**: Preserve original filename
- **Note**: Add reference in source README

### ADRs
- **Location**: `adr/`
- **Naming**: `ADR-{NNN}-{kebab-title}.md` (numbered sequentially)
- **Status**: Immutable once accepted

### Debt
- **Location**: `debt/`
- **Naming**: `{NN}-{topic}.md` (numbered by priority)
- **Status**: Updated as resolved

---

**Audience**: Core team only
**Maintainer**: Architecture team
