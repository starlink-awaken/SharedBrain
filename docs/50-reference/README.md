---
Type: Index
Status: ACTIVE
Layer: L3
Class: Gene
Created: '2026-03-07'
Updated: '2026-03-07'
Summary: Reference section index — standards, whitepapers, and technical deep-dives for SharedBrain B-OS
Tags:
  - reference
  - standards
  - whitepapers
  - index
Authority: docs/AGENTS.md
---

# 📚 Reference

Stable technical reference material: naming conventions, project standards, research whitepapers, and deep-dive analyses. Unlike State docs, these change infrequently — they are reference anchors for the rest of the documentation corpus.

## 0. 形式化摘要 ≝

```logic
Reference(SharedBrain) :
    Define(Standards)    : naming-conventions, frontmatter-rules, doc-standards
    Define(Whitepapers)  : research-papers, evolution-analyses, architectural-studies
□ (Reference_Stable ↔ ∀ doc ∈ Reference: ¬RequiresSync(doc) ∧ LowChangeRate(doc))
Constraint: "[!]" (Stability_Gate — changes require review)
```

## 🤖 AI Semantic Context

> Reference docs are **stable anchors**. When you need to know "how should X be named?" or "what is the research basis for Y?", look here.
> Do **not** treat whitepapers as current system state — they are research and design studies.

## 📂 Contents

### 📐 Standards
Normative conventions governing this project:

| File | Purpose |
|------|---------|
| [standards/01-naming-convention.md](standards/01-naming-convention.md) | File/directory naming rules, frontmatter requirements, doc type taxonomy |

### 📄 Whitepapers
Research and architectural analysis papers (read-only historical reference):

| File | Topic | Date |
|------|-------|------|
| [whitepapers/29-omni-evolution-whitepaper.md](whitepapers/29-omni-evolution-whitepaper.md) | Omni-evolution architectural study | 2026-03 |
| [whitepapers/20260304-universal-synapse-evolution.md](whitepapers/20260304-universal-synapse-evolution.md) | Universal Synapse evolution analysis | 2026-03-04 |

## 📋 Adding Reference Docs

- **Standards**: `standards/{NN}-{topic}.md` — numbered, no date (versioned via git)
- **Whitepapers**: `whitepapers/YYYYMMDD-{topic}.md` — dated, immutable once published
- All reference docs require frontmatter with `Type: Reference`, `Status`, and `Summary`

---

**Audience**: All developers and architects
**Maintainer**: Architecture team
