---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L3
---


# 05-Actors Layer

**Purpose**: Actors Layer - Roles, Agents, and Workers
**Score**: 298 (high complexity)
**Files**: 48 files, 32 subdirectories, 45 code files

## STRUCTURE
```
05-actors/
├── 01-roles/             # Role definitions, permissions
├── 02-board/             # Board operations, decision-making
├── 03-workers/           # Worker definitions, execution
└── 04-workers-hub/       # Workers hub orchestration
```

## WHERE TO LOOK
| Component | Location | Role |
|-----------|----------|------|
| Roles | 01-roles/ | Role definitions, access control |
| Board | 02-board/ | Decision-making, approvals |
| Workers | 03-workers/ | Worker implementation |
| Workers Hub | 04-workers-hub/ | Orchestration, task distribution |

## CONVENTIONS
- Role-based access control enforced by 03-core/Security/
- Board approves all major decisions (RFC workflow)
- Workers execute tasks asynchronously via Hive
- GLOBAL_TODO.md tracks execution tasks

## ANTI-PATTERNS
- NEVER bypass Board approval for major decisions
- NEVER execute tasks outside role permissions
- NEVER modify Workers Hub while workers are active

## NOTES
- Actors execute strategies from 03-vision/
- Workers Hub coordinates via 08-infrastructure/01-hive/