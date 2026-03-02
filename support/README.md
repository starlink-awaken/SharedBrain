# Support Directory

This directory contains support tools, data, and resources for the SharedBrain B-OS system.

## Structure

```
support/
├── docs/                  # Support documentation
│   └── full_system.hifi.json  # System configuration
└── migration/             # Migration and fix scripts
    ├── fix_all_authority_issues.py    # Fix authority issues
    ├── fix_all_imports.py             # Fix import issues
    ├── fix_cli_worker_hci.py          # Fix CLI worker HCI
    ├── fix_cli_worker_metabolism.py   # Fix CLI worker metabolism
    ├── fix_db_schema.py               # Fix database schema
    ├── fix_final_import.py            # Fix final import
    ├── fix_import_metabolism.py       # Fix import metabolism
    ├── fix_import_metabolism2.py      # Fix import metabolism v2
    ├── fix_mcp_ack.py                # Fix MCP ACK
    ├── fix_mcp_memory.py             # Fix MCP memory
    ├── fix_orchestrator_dynamic_spawn.py  # Fix orchestrator spawn
    └── fix_orchestrator_memory.py    # Fix orchestrator memory
```

## Migration Scripts

The `migration/` directory contains one-time migration and fix scripts for:
- Database schema updates
- Import path fixes
- Authority chain repairs
- MCP protocol fixes
- Orchestrator fixes

### Usage

These scripts are typically run once to fix specific issues:

```bash
# Fix authority issues
python3 support/migration/fix_all_authority_issues.py

# Fix database schema
python3 support/migration/fix_db_schema.py

# Fix import issues
python3 support/migration/fix_all_imports.py
```

**Note**: Migration scripts modify databases and code. Always backup before running.

## Documentation

The `docs/` subdirectory contains:
- **full_system.hifi.json**: Complete system configuration in HiFi format

## Related Directories

- **bin/**: Executable scripts and CLI tools
- **docs/**: Main documentation
- **organs/**: B-OS organ implementations
- **nucleus/**: B-OS core systems

## History

- **March 3, 2026**: Migration scripts moved from `tools/migration/` to `support/migration/`
- **March 2, 2026**: Initial support directory structure
