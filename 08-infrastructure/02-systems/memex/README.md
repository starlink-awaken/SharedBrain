---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Memex (Hippocampal Brain)

## 1. Overview
Memex is the **Hippocampal Brain** of SharedBrain. It transforms the static file system (`07-memory`) into a dynamic, semantic knowledge graph.

## 2. Core Functions
1.  **Note Construction**: Auto-tagging and metadata extraction.
2.  **Link Generation**: Semantic similarity (Vector) + Co-occurrence (Graph).
3.  **Memory Evolution**: Updating old nodes with new insights.

## 3. Architecture
- **Storage**: Markdown Files (Source of Truth).
- **Index**: SQLite (Vector + FTS5) via ZeroClaw.
- **Graph**: Adjacency List maintained in SQLite.

## 4. Roadmap
- **Sprint 2.4**: Graph Engine Prototype.
- **Sprint 2.6**: Full Integration with ZeroClaw.
