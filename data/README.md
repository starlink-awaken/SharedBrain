---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Data Directory

This directory contains all persistent data for SharedBrain B-OS.

## Structure

```
data/
├── db/             # Database files
│   ├── core/      # Core system databases
│   └── organs/    # Organ-specific databases
├── user/           # User data
└── cache/          # Data cache
```

## Database Organization

### Core Databases
- `sessions.db` - Session management
- `registry.db` - System registry
- `synapse_registry.db` - Synapse registry

### Organ Databases
Each organ has its own subdirectory:
- `organs/economy/metabolic.db`
- `organs/immunity/audit_log.db`
- `organs/memory/nks_graph.db`
- etc.

## Backup Strategy

- **Daily backups**: Automated at 2 AM
- **Retention**: 7 daily, 4 weekly, 12 monthly
- **Location**: `data/db/backup/`

## Maintenance

- **Vacuum**: Weekly (compress databases)
- **Analyze**: Daily (update statistics)
- **Integrity check**: Weekly

---
**Maintainer**: Database Team
