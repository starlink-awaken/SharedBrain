---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: 2026-02-20
Owner: TBD
Layer: L3
---


# SharedBrain Knowledge Base

**Generated:** 2026-02-19
**Commit:** 1a8f009
**Branch:** main

## OVERVIEW
Constitutionalized digital life system with 10-layer architecture (L-2 → L4). @Prime's意志延伸，Epoch Alpha active.

## STRUCTURE
```
/Volumes/Model/Workspace/SharedBrain/
├── 00-origin/         # L-2 起源层 - Genesis, Identity, Blueprint
├── 01-philosophy/     # L-1 哲学层 - 12-Dim Framework, Theory
├── 02-heaven/         # L0  天道层 - SEALED Laws, Constitution
├── 03-vision/         # L1  愿景层 - Mission, Strategy, Roadmap
├── 04-governance/     # L2  治理层 - RFCs, Standards, Protocols
├── 05-actors/         # L3  角色层 - Board, Workers, Workers Hub
├── 06-context/        # L3  上下文 - RFCs, Sessions, Projects
├── 07-memory/         # L4  记忆层 - SQLite, Vector, Event Log
├── 08-infrastructure/ # L4  基建层 - Matrix, Cortex, SkillForge
├── 09-output/         # L4  产出层 - Reports, Archives, Dashboards
├── 10-support/        # L4  支持层 - Scripts, Tools, Templates (6.8k community files)
└── brain              # CLI entry point
```

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| System config | CONFIGURATION.md | Centralized YAML + env vars |
| Identity/SOUL | SOUL.md, 00-origin/ | Constitutional core |
| Philosophy | 01-philosophy/ | 12-dimension framework |
| Meta-Rules | 02-heaven/ | SEALED - enforced by Governor |
| Strategy/Roadmap | 03-vision/ | Mission, KPIs |
| Governance | 04-governance/ | RFCs, SOPs, protocols |
| Workers/Tasks | 05-actors/, GLOBAL_TODO.md | Board, execution |
| Context/Sessions | 06-context/ | RFCs, sessions, projects |
| Event Log | 07-memory/01-event-log/ | 3PC sync (SQLite/Git/Vector) |
| Cognitive systems | 08-infrastructure/ | Matrix, Cortex, SkillForge |
| Reports | 09-output/ | Whitepapers, audits |
| CLI interface | brain (shell script) | ./brain [command] |

## CONVENTIONS
- **Code style**: Ruff (linter), Black (formatter), isort (imports), mypy (type-check)
- **Line length**: 100 chars max
- **Testing**: pytest with extensive coverage
- **Documentation**: Markdown with YAML frontmatter (Type, Status, Version, Owner, Created)
- **Naming**: Layer-based (00-10 prefix), snake_case for Python
- **Architecture**: Constitutional, not standard MVC/src layout

## ANTI-PATTERNS (THIS PROJECT)
- **2847 TODO/FIXME** items tracked in 06-context/02-todos/
- **37 FIXME (P0)** critical items requiring immediate attention
- **NEVER bypass In-situ Governor** - Runtime enforcement
- **NEVER edit SEALED directories** (02-heaven/) directly
- **DEPRECATED RFCs** - Check status before implementation
- **ALWAYS use ./brain [command]** for system operations
- **DO NOT** use Write tool on existing AGENTS.md files - use Edit instead

## UNIQUE STYLES
- **Layer map files**: `.layermap.yaml` in each pillar directory
- **INDEX.md vs README.md**: INDEX for navigation, README for content
- **RFC workflow**: Proposal → Board审议 → Implement → Review
- **Neural Pulsar**: 5-min autonomous heartbeat (Sense→Align→Act→Eval→Evolve)
- **3PC Memory Sync**: Event Log → SQLite (hot) + Git (audit) + Vector (semantic)

## COMMANDS
```bash
./brain status              # System state check
./brain question "[query]"   # Cortex command (autonomous loop)
./brain show               # Visualize state
./brain sync               # Governance sync
./brain find "[term]"      # Smart retrieval
./brain check              # Three-level self-check
./brain shutdown           # Graceful exit
```

## NOTES
- **Epoch Alpha**: Architecture singularity closed, In-situ Governor + Neural Pulsar active
- **Entry point**: ./brain CLI script (not Python main.py)
- **10-support/06-infrastructure/02-systems/skillforge/registry/community**: 6,871 skill files
- **macOS-only CI**: Uses specific runner configuration
- **No pip cache in CI**: Optimized for speed