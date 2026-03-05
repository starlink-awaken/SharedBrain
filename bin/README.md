---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for README.md'
Tags:
- auto-metadata
---

# B-OS Binaries

This directory contains executable scripts and tools for the SharedBrain B-OS system.

## Directory Structure

```
bin/
├── bos                    # Main CLI entry point (wrapper script)
├── bos_cli/               # B-OS Command Line Interface
├── bos_daemon/            # B-OS Daemon (FastAPI server)
├── ops/                   # Operational scripts
│   ├── bos_monitor.py      # B-OS monitoring tool
│   ├── bos_shell.py       # Unified shell interface
│   ├── run_bos.py         # B-OS runtime
│   ├── start_passive_workers.py  # Start passive worker nodes
│   └── scale_swarm.sh     # Swarm scaling script
├── devtools/              # Development tools
│   ├── authority_audit.py  # Authority chain audit tool
│   ├── workspace_mapper.py # Workspace mapping tool
│   ├── total_phagocytosis.py # Phagocytosis tool
│   ├── register_cognitive_nodes.py # Cognitive node registration
│   ├── scan_hardcoded_paths.py # Hardcoded path scanner
│   ├── scan_organs_metadata.py # Scan and fix organs YAML metadata
│   ├── fix_organs_metadata.py # Batch fix organs YAML metadata
│   ├── fix_zcore_metadata.py # Batch fix Z-Core YAML metadata
│   ├── mcp_avatar_swarm_tools.py # MCP Avatar Swarm tools
│   ├── health_dashboard.py # System health dashboard
│   ├── impact_tracker.py # Impact tracking and diffusion analysis
│   ├── architecture_review.py # Architecture quality analysis
│   └── hooks/            # Pre-commit hooks
│       ├── yaml_metadata_hook.py # YAML metadata validation
│       ├── hardcoded_path_hook.py # Hardcoded path detection
│       └── code_quality_hook.py # Code quality checks
└── examples/              # Example scripts and demos
    ├── run_swarm_demo.py  # Swarm demo
    ├── run_active_avatar_demo.py  # Active avatar demo
    └── multi_authority_example.py # Multi-authority example
```

## Usage

### CLI Entry Point

```bash
# Use the main CLI wrapper
./bos <command>

# Or run the module directly
python -m bin.bos_cli.main <command>
```

### Operational Scripts

```bash
# Start B-OS Daemon
python3 bin/bos_daemon/main.py

# Monitor B-OS
python3 bin/ops/bos_monitor.py

# Use unified shell
python3 bin/ops/bos_shell.py

# Run B-OS
python3 bin/ops/run_bos.py

# Start passive workers
python3 bin/ops/start_passive_workers.py

# Scale swarm
bash bin/ops/scale_swarm.sh
```

### Development Tools

```bash
# Run authority audit
python3 bin/devtools/authority_audit.py

# Scan for hardcoded paths
python3 bin/devtools/scan_hardcoded_paths.py

# Map workspace
python3 bin/devtools/workspace_mapper.py

# Run total phagocytosis
python3 bin/devtools/total_phagocytosis.py

# Register cognitive nodes
python3 bin/devtools/register_cognitive_nodes.py

# Scan organs metadata for issues
python3 bin/devtools/scan_organs_metadata.py

# Fix organs YAML metadata
python3 bin/devtools/fix_organs_metadata.py

# Fix Z-Core YAML metadata
python3 bin/devtools/fix_zcore_metadata.py

# Show system health dashboard
python3 bin/devtools/health_dashboard.py

# Track impact of file changes
python3 bin/devtools/impact_tracker.py <file_path> [--max-depth N]

# Review architecture quality
python3 bin/devtools/architecture_review.py [--format json]

# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run pre-commit hooks manually
pre-commit run --all-files
```

### Examples

```bash
# Run swarm demo
python3 bin/examples/run_swarm_demo.py

# Run active avatar demo
python3 bin/examples/run_active_avatar_demo.py

# Run multi-authority example
python3 bin/examples/multi_authority_example.py
```

## Categories

### `/bin` (Root)
Main entry points and core executables:
- **bos**: Main CLI wrapper script
- **bos_cli/**: Command Line Interface implementation
- **bos_daemon/**: B-OS Daemon (FastAPI server)

### `/bin/ops`
Operational scripts used for daily system operation and monitoring.

### `/bin/devtools`
Development tools used by developers for system maintenance, debugging, and auditing.

### `/bin/examples`
Example scripts demonstrating B-OS capabilities and usage patterns.

## Quick Reference

| Script | Purpose | Category |
|--------|---------|----------|
| `bin/bos` | Main CLI entry | Core |
| `bin/bos_daemon/main.py` | B-OS Daemon | Core |
| `bin/ops/bos_monitor.py` | Monitoring | Ops |
| `bin/ops/bos_shell.py` | Unified shell | Ops |
| `bin/ops/start_passive_workers.py` | Worker management | Ops |
| `bin/devtools/authority_audit.py` | Authority audit | Devtools |
| `bin/devtools/scan_hardcoded_paths.py` | Path scanning | Devtools |
| `bin/devtools/scan_organs_metadata.py` | YAML metadata scan | Devtools |
| `bin/devtools/fix_organs_metadata.py` | Fix organs YAML metadata | Devtools |
| `bin/devtools/fix_zcore_metadata.py` | Fix Z-Core YAML metadata | Devtools |
| `bin/devtools/health_dashboard.py` | Health monitoring | Devtools |
| `bin/devtools/impact_tracker.py` | Impact tracking | Devtools |
| `bin/devtools/architecture_review.py` | Architecture review | Devtools |
| `bin/examples/run_swarm_demo.py` | Swarm demo | Examples |

## Environment Variables

Most scripts expect the following environment variables:

```bash
# SharedBrain root directory (required)
export BOS_ROOT=/path/to/SharedBrain

# Optional: BOS Daemon URL
export BOS_DAEMON_URL=http://127.0.0.1:7420
```

## Dependencies

Scripts in `bin/` may require:
- Python 3.14+
- Dependencies installed via `pip install -e .`
- Proper PYTHONPATH configuration

## Testing

To test scripts after reorganization:

```bash
# Run daemon health check
python3 -m pytest tests/integration/D-Domains/test_pulsar_daemon_health.py

# Test authority audit
python3 bin/devtools/authority_audit.py --format tree
```

## Migration Notes

This directory was reorganized on March 3, 2026:

- Development tools moved from `bin/` → `bin/devtools/`
- Operational scripts moved from `bin/` → `bin/ops/`
- Demo scripts moved from `bin/` → `bin/examples/`
- Documentation moved from `bin/README_AUTHORITY_AUDIT.md` → `docs/README_AUTHORITY_AUDIT.md`
- Tools subdirectory merged into `bin/devtools/`
- `tools/` directory (metadata fix tools) moved to `bin/devtools/`

All script references have been updated in:
- Test files
- Documentation
- Other scripts

## See Also

- **docs/**: Documentation
- **support/**: Support tools and data
- **organs/**: B-OS organ implementations
- **nucleus/**: B-OS core systems
