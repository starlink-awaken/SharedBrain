---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L3
---


# 06-Context Layer

**Purpose**: Context Layer - RFCs, Sessions, and Projects
**Score**: 1403 (high complexity)
**Files**: 253 files, 74 subdirectories, 248 code files

## STRUCTURE
```
06-context/
├── 01-rfc/              # RFCs (active, archived, backlog, templates)
├── 02-todos/             # TODO tracking (GLOBAL_TODO.md, categorized items)
├── 03-sessions/          # Session management
└── 04-projects/          # Project tracking
```

## WHERE TO LOOK
| Component | Location | Role |
|-----------|----------|------|
| Active RFCs | 01-rfc/active/ | Proposed changes under review |
| RFC templates | 01-rfc/templates/ | RFC creation patterns |
| Global TODO | 02-todos/GLOBAL_TODO.md | System-wide task tracking |
| Categorized TODOs | 02-todos/ | Priority-tagged items |
| Sessions | 03-sessions/ | Context persistence |
| Projects | 04-projects/ | Project metadata & tracking |

## CONVENTIONS
- RFC workflow: Proposal → Board审议 → Implement → Review
- TODO priority levels: P0 (37 critical), P1, P2, P3
- YAML frontmatter for all RFC/TODO/Project docs (Type, Status, Version, Owner, Created)

## ANTI-PATTERNS
- **DEPRECATED RFCs** - Check status before implementation
- NEVER modify GLOBAL_TODO.md directly - use proper TODO workflow
- NEVER implement RFCs without Board approval

## NOTES
- 2847 TODO/FIXME items tracked system-wide
- 37 P0 items require immediate attention
- RFC system drives all governance changes