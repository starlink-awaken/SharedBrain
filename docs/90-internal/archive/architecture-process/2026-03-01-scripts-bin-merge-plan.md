---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Scripts to Bin Merge Plan

## Analysis

### Current Structure

**scripts/** directory:
- `architecture_cleanup.py` - standalone cleanup script
- `architecture_consolidation.py` - consolidation script
- `cleanup_config.yaml` - configuration file
- `parallel_architecture_consolidation.py` - parallel consolidation
- `verify_consolidation.py` - verification script
- `architecture_cleanup/` - module (orchestrator, validator, etc.)
- `governance/` - governance scripts (architecture_validator.py)

**bin/** directory:
- `bos_cli/` - CLI tool
- `bos_daemon/` - daemon tools
- `devtools/` - development tools (many scripts)
- `examples/` - example scripts
- `ops/` - operational scripts

### Finding
The `scripts/` directory is redundant with `bin/devtools/`. All scripts in `scripts/` should be moved to appropriate locations in `bin/`.

## Merge Actions

| Source | Destination | Reason |
|--------|-------------|--------|
| `scripts/architecture_cleanup.py` | `bin/devtools/architecture_cleanup.py` | Development tool |
| `scripts/architecture_consolidation.py` | `bin/devtools/architecture_consolidation.py` | Development tool |
| `scripts/parallel_architecture_consolidation.py` | `bin/devtools/parallel_architecture_consolidation.py` | Development tool |
| `scripts/verify_consolidation.py` | `bin/devtools/verify_consolidation.py` | Development tool |
| `scripts/cleanup_config.yaml` | `bin/devtools/cleanup_config.yaml` | Config for cleanup tools |
| `scripts/architecture_cleanup/` | `bin/devtools/architecture_cleanup/` | Module consolidation |
| `scripts/governance/architecture_validator.py` | `bin/devtools/governance/architecture_validator.py` | Governance tool |

## Post-Merge Actions

1. Remove empty `scripts/` directory
2. Update any imports that reference `scripts/`
3. Verify all moved scripts still work correctly
4. Update documentation if needed
