---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L4
---


# 08-Infrastructure Layer

**Purpose**: Infrastructure Layer - Systems, Hive, and Core
**Score**: 7188 (highest complexity)
**Files**: 1496 files, 270 subdirectories, 1080 code files

## STRUCTURE
```
08-infrastructure/
├── 01-hive/              # Message bus (Inbox, Archive, Messages)
├── 02-systems/           # Matrix, Cortex, SkillForge
├── 03-core/              # Security, Cost, Observability, Governance
└── 04-operators/         # Operators for execution
```

## WHERE TO LOOK
| System | Location | Role |
|---------|----------|------|
| Matrix | 02-systems/matrix/ | Sense system state, compute Coherence |
| Cortex | 02-systems/cortex/ | Unified Sense-Think-Act loop |
| SkillForge | 02-systems/skillforge/ | Skill composition, EGMP RFCs |
| Hive | 01-hive/ | Message bus architecture |
| Security | 03-core/Security/ | Policy enforcement |
| Skill registry | 02-systems/skillforge/registry/community/ | 6,871 community skills |

## CONVENTIONS
- Law-Code Isomorphism: Rules from `02-heaven` enforced on infrastructure
- Operator pattern: 04-operators/ for execution units
- Hive messaging: Inbox/Archive pattern for async communication

## ANTI-PATTERNS
- NEVER bypass Matrix for state sensing
- NEVER modify skill registry directly - use SkillForge API
- NEVER bypass Security policy engine

## NOTES
- Cognitive Nervous System (L3) lives here
- SkillForge 2.0 translates EGMP RFCs to executable skills