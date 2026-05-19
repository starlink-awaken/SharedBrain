---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 99-internal (Process Docs)

This directory is **process-oriented**, not final truth.  
Use it for in-flight execution context, planning, and work logs.

## Boundary

- Process docs (this directory): mutable, iterative, in-progress
- Result docs (accepted outcomes): `docs/90-internal/` and public doc trees

## Structure

| Path | Purpose |
|---|---|
| `01-reports/` | Working analysis snapshots |
| `02-plans/` | Planning drafts and staged rollout plans |
| `03-adrs/` | Decision drafts or ADR working sets |
| `04-archive/` | Internal historical context |
| `05-wip/active/` | Current execution tracks |
| `05-wip/completed/` | Completed process records pending promotion/archival |

## Promotion rules (SSOT hygiene)

When a process document becomes accepted truth:

1. Promote/summarize it into the corresponding result-doc location.
2. Keep a pointer in `99-internal/` as historical context.
3. Mark status clearly to avoid dual-SSOT conflicts.

## Canonical references

- Docs hub: [../README.md](../README.md)
- Result docs (internal): [../90-internal/README.md](../90-internal/README.md)
- User docs: [../01-users/README.md](../01-users/README.md)
- Developer docs: [../02-developers/README.md](../02-developers/README.md)
