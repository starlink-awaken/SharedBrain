---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L4
---


# 07-Memory Layer

**Purpose**: Memory Layer - Feedback, Knowledge, and State
**Score**: 3762 (very high complexity)
**Files**: 742 files, 196 subdirectories, 572 code files

## STRUCTURE
```
07-memory/
├── 01-event-log/         # Event Log (3PC sync source)
├── 02-feedback/           # User feedback and learning
├── 03-knowledge/         # Knowledge base
└── 04-state/            # System state persistence
```

## WHERE TO LOOK
| System | Location | Role |
|---------|----------|------|
| Event Log | 01-event-log/ | Primary sync source for 3PC |
| SQLite DB | 04-state/ | Hot storage (3PC sync) |
| Git audit trail | .git/ | Audit storage (3PC sync) |
| Vector DB | 04-state/vector/ | Semantic search (3PC sync) |
| Knowledge base | 03-knowledge/ | Structured knowledge storage |
| Feedback | 02-feedback/ | User interactions & learning signals |

## CONVENTIONS
- 3PC Memory Sync: Event Log → SQLite (hot) + Git (audit) + Vector (semantic)
- Event-first: All state changes logged to Event Log before other storage
- YAML frontmatter for knowledge documents

## ANTI-PATTERNS
- NEVER modify SQLite directly - always go through Event Log
- NEVER bypass Git audit trail
- NEVER use Vector DB as primary storage (semantic layer only)

## NOTES
- 3PC ensures consciousness continuity and truthfulness
- SQLite is hot storage (fast reads/writes)
- Git provides immutable audit trail
- Vector enables semantic search across memory