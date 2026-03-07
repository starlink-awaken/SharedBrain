---
Type: Reference
Status: ACTIVE
Layer: L3
Class: Gene
Created: '2026-03-07'
Updated: '2026-03-07'
Summary: Naming conventions for files, directories, and frontmatter in the SharedBrain B-OS documentation corpus
Tags:
  - standards
  - naming
  - conventions
  - frontmatter
  - reference
Authority: docs/AGENTS.md
---

# 📐 Naming Conventions

Normative naming rules for all files and directories in the SharedBrain B-OS project. These rules are enforced by `Z-Spore/engine/primordial_toolkit.py` and the document standards law (`R0-ACT-SYS-ST01-03`).

## 0. 形式化摘要 ≝

```logic
Naming(SharedBrain) :
    Define(Formats) : {Numbered, Dated, RFC, State, Process}
    Define(Cases)   : {kebab-case: dirs+docs, UPPER_SNAKE: legacy-caps-only}
□ (Name_Valid(f) ↔ Matches_Pattern(f, Formats) ∧ Lowercase_Kebab(f))
Constraint: "[!!]" (Zero_Ambiguity — every file must be unambiguously classifiable)
```

## 1. Directory Naming

| Rule | Pattern | Example |
|------|---------|---------|
| Numbered section dirs | `{NN}-{kebab-topic}/` | `20-architecture/`, `50-reference/` |
| Sub-directories | `{kebab-topic}/` | `whitepapers/`, `standards/`, `active/` |
| Date-scoped dirs | `YYYYMMDD-{kebab-topic}/` | `20260302-role-worker-decoupling/` |
| **No** UPPER_CASE dirs | ~~`ARCHITECTURE/`~~ | ❌ Deprecated — legacy only |

## 2. File Naming

### 2.1 State Documents
State docs are **never dated** — they track current truth and are versioned via git.

```
{NN}-{kebab-topic}.md
```

| Example | Context |
|---------|---------|
| `10-evolution-roadmap-2026.md` | Active roadmap in `10-strategy/` |
| `21-b-os-architecture.md` | Architecture doc in `20-architecture/` |
| `01-naming-convention.md` | This file in `50-reference/standards/` |

### 2.2 Process Documents (Dated)
Process docs carry a date prefix because they are point-in-time records.

```
YYYYMMDD-{kebab-topic}.md
```

| Example | Context |
|---------|---------|
| `20260302-architecture-evolution.md` | Implementation record |
| `20260301-leviathan-omni-evolution.md` | Historical strategy paper |

For time-precise records (same-day disambiguation):

```
YYYYMMDD-HHMMSS-{kebab-topic}.md
```

### 2.3 RFC Documents
Formal change proposals. Immutable once accepted.

```
RFC-{NNN}-{kebab-title}.md
```

| Example | Context |
|---------|---------|
| `RFC-003-Universal-Storage-DAL.md` | Universal Storage DAL proposal |

### 2.4 README Files
Every directory with substantive content **must** have a `README.md`.

```
README.md  (always UPPER-case, no prefix)
```

### 2.5 Legacy UPPER_CASE Files
Legacy files like `ARCHITECTURE_AUDIT.md` use UPPER_SNAKE_CASE. New files must not use this pattern — it is deprecated.

## 3. Frontmatter Requirements

Every `.md` document must begin with YAML frontmatter:

```yaml
---
Type: <State|Reference|Process|Internal|Index|Law>
Status: <ACTIVE|DRAFT|DEPRECATED|ARCHIVED>
Layer: <L1|L2|L3|L4|L5>
Summary: '<one-sentence description — used by AI agents for navigation>'
Created: 'YYYY-MM-DD'
Updated: 'YYYY-MM-DD'
Tags:
  - kebab-tag
  - another-tag
---
```

### Required Fields

| Field | Required | Values |
|-------|---------|--------|
| `Type` | ✅ | `State`, `Reference`, `Process`, `Internal`, `Index`, `Law` |
| `Status` | ✅ | `ACTIVE`, `DRAFT`, `DEPRECATED`, `ARCHIVED` |
| `Summary` | ✅ | Single sentence, ≤ 120 chars, AI-readable |
| `Layer` | ✅ | `L1`–`L5` (corresponds to section hierarchy) |
| `Updated` | ✅ | ISO 8601 date `YYYY-MM-DD` |

### Optional Fields

| Field | Purpose |
|-------|---------|
| `Owner` | Responsible party (e.g., `@Sisyphus`) |
| `Version` | Semantic version for versioned docs |
| `Class` | `Gene` (rules/law), `Organ` (implementation), `Spore` (output) |
| `Tags` | Array of kebab-case discovery tags |
| `Upstream` | Path to governing law/standard |

## 4. Document Type Reference

| Type | When to Use | Naming | Has Date? |
|------|------------|--------|----------|
| **State** | Current system truth (architecture, API, roadmap) | `{NN}-{topic}.md` | No — git-versioned |
| **Reference** | Stable reference material (standards, whitepapers) | `{NN}-{topic}.md` or `YYYYMMDD-{topic}.md` | Optional |
| **Process** | Historical records, implementation reports | `YYYYMMDD-{topic}.md` | ✅ Required |
| **Index** | Section README / navigation file | `README.md` | No |
| **Internal** | ADRs, debt, governance | `ADR-{NNN}-{topic}.md` or `{NN}-{topic}.md` | Varies |
| **Law** | Normative rules (Z-Core/L2-Law/) | `R{N}-ACT-SYS-{code}_{topic}.md` | No |

## 5. Layer Reference

| Layer | Sections | Description |
|-------|---------|-------------|
| L1 | `00-overview/`, `10-strategy/` | Decision-level: vision, strategy |
| L2 | `20-architecture/` | Design-level: system architecture |
| L3 | `25-implementation/`, `30-user-guides/`, `50-reference/` | Implementation and reference |
| L4 | `40-operations/`, `60-api/` | Operational and API-level |
| L5 | `90-internal/` | Internal governance |

## 6. Quick Reference Cheat Sheet

```
docs/
├── {NN}-{section}/
│   ├── README.md                       # Index — required
│   ├── {NN}-{kebab-topic}.md           # State doc — no date
│   ├── YYYYMMDD-{kebab-topic}.md       # Process doc — dated
│   └── RFC-{NNN}-{kebab-title}.md      # RFC — formal proposal
├── 90-internal/
│   ├── adr/ADR-{NNN}-{kebab-title}.md  # ADR — immutable once accepted
│   └── archive/{section}/{filename}    # Archived — preserve original name
└── README.md                           # Master index — this is docs/README.md
```

---

**Audience**: All contributors
**Maintainer**: Architecture team
**Governing standard**: `nucleus/Z-Core/L2-Law/rules/R0-ACT-SYS-ST01-01_architecture_standard.md`
