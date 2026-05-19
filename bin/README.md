---
Type: Documentation
Status: ACTIVE
Version: 2.0.0
Owner: '@Builder'
Layer: L0
Summary: 'Reference guide for bin/ — entry points, devtools, ops scripts, and examples.'
Tags:
- bin
- devtools
- cli
- ops
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---

# B-OS `bin/` — Scripts & Tools Reference

`bin/` contains every executable script, tool, and helper used to **run**, **develop**, and **operate** the SharedBrain B-OS system.

---

## Directory Structure

```
bin/
├── bos                        # CLI entry point (bash wrapper → bos_cli)
├── bos-dev                    # Unified developer entry point
├── bos_cli/                   # B-OS CLI client
│   ├── main.py                # Command implementations
│   ├── api_client.py          # HTTP client for daemon API
│   └── ui.py                  # TUI helper utilities
├── bos_daemon/                # Thin shim → delegates to kernel bos_daemon package
│   ├── main.py                # Re-exports FastAPI app from kernel infrastructure
│   └── swarm_standby.py       # Re-exports swarm starter from kernel infrastructure
├── devtools/                  # Developer tools
│   ├── governance/            # Architecture compliance & ADR management
│   ├── hooks/                 # Pre-commit hooks
│   ├── cleanup/               # Operational cleanup utilities
│   ├── docs_alignment/        # Docs-code alignment scanner
│   ├── architecture_cleanup/  # Phased architecture cleanup orchestrator
│   ├── validation/            # File structure validation
│   ├── cron/                  # Scheduled maintenance jobs
│   ├── health_dashboard.py    # Live TUI health monitor (bos dev health)
│   ├── smart_test_runner.py   # Intelligent test selector (NKS-powered)
│   ├── benchmark_nks.py       # NKS graph performance benchmarks
│   ├── nks_dashboard.py       # NKS knowledge graph TUI
│   ├── workspace_mapper.py    # Multi-project workspace cognitive map
│   ├── arena_engine.py        # Agent performance evaluation engine
│   ├── scan_hardcoded_paths.py # Hardcoded path AST scanner
│   ├── rule_models.py         # Rule data models (library)
│   ├── rule_validator.py      # L2-Law rule compliance validator
│   ├── compile_rules.py       # Rule matrix compiler
│   ├── architecture_review.py # Architecture quality scanner
│   ├── impact_tracker.py      # Change impact analysis
│   ├── mcp_avatar_swarm_tools.py # Swarm discovery & orchestration
│   ├── register_cognitive_nodes.py # Cognitive node registration
│   ├── sync_ssot.py           # SSOT integrity sync
│   ├── doc_state_updater.py   # Doc state management
│   └── ... (see devtools catalog for full list)
├── docs/archive/legacy_20260428/examples/                  # Reference demos and usage examples
└── ops/                       # Operational scripts
    ├── deployments/           # Docker/K8s deployment configs
    ├── bos_monitor.py         # CLI monitoring & diagnostics
    ├── run_bos.py             # System ignition script
    ├── start_passive_workers.py # Passive worker spawner
    ├── scale_swarm.sh         # Swarm scaling
    ├── generate-test-report.sh # CI test report generator
    └── run-tests.sh           # Test execution script
```

---

## Quick Start

The three main entry points for daily use:

### 1. `bos` — CLI client

```bash
# Interact with a running B-OS daemon
./bin/bos status
./bin/bos call <uri> [--payload '{"k":"v"}'] [--control-plane '{"role_state":{"role_id":"operator"},"policies":[]}']
./bin/bos --help
```

`bos call` follows the Wave 1 execution contract: `bos://execution/*` requests
auto-attach the active possession session, other BOS URIs only forward an
explicit `--control-plane`, and only
`bos://execution/swarm/governance_action` is allowlisted for unresolved
execution fallback.

### 2. `bos-dev` — Developer tasks (deprecated; use `bos dev`)

```bash
# Compatibility shim: still works, but prints a deprecation warning.
# Prefer the unified bos entrypoint:
./bin/bos dev lint            # ruff check + auto-fix
./bin/bos dev test            # pytest tests/unit/
./bin/bos dev check           # governance + architecture review
./bin/bos dev health          # live TUI health dashboard
./bin/bos dev audit           # authority-chain audit
./bin/bos dev scan            # scan for hardcoded paths
./bin/bos dev validate        # validate L2-Law rules
./bin/bos dev catalog         # open the devtools catalog
bin/bos-dev --help            # compatibility shim help
```

### 3. `ops/bos_monitor.py` — Monitoring

```bash
# Monitor a running B-OS system
python3 -m bin.ops.bos_monitor
python3 -m bin.ops.bos_monitor --help
```

---

## Developer Tools Reference

Full catalog: [`docs/50-reference/52-devtools-catalog.md`](../docs/50-reference/52-devtools-catalog.md)

| Tool | Command | Category |
|------|---------|----------|
| `health_dashboard.py` | `./bin/bos dev health` | Analysis |
| `smart_test_runner.py` | `python bin/devtools/testing/smart_test_runner.py` | Testing |
| `benchmark_nks.py` | `python bin/devtools/nks/benchmark_nks.py` | Testing |
| `nks_dashboard.py` | `python bin/devtools/monitoring/nks_dashboard.py` | Analysis |
| `workspace_mapper.py` | `python bin/devtools/workspace/workspace_mapper.py` | Analysis |
| `arena_engine.py` | `python bin/devtools/arena_engine.py` | Testing |
| `architecture_review.py` | `./bin/bos dev check` | Architecture |
| `governance/governance.py` | `./bin/bos dev check` | Architecture |
| `governance/adr_manager.py` | `python bin/devtools/governance/adr_manager.py` | Architecture |
| `compile_rules.py` | `python bin/devtools/rules/compile_rules.py` | Architecture |
| `rule_validator.py` | `./bin/bos dev validate` | Architecture |
| `authority_audit.py` | `./bin/bos dev audit` | Architecture |
| `scan_hardcoded_paths.py` | `./bin/bos dev scan` | Code Quality |
| `convert_print_to_log.py` | `python bin/devtools/convert_print_to_log.py` | Code Quality |
| `repair_metadata_wrappers.py` | `python bin/devtools/repair_metadata_wrappers.py` | Code Quality |
| `sync_ssot.py` | `python bin/devtools/sync_ssot.py` | Code Quality |
| `impact_tracker.py` | `python bin/devtools/monitoring/impact_tracker.py` | Analysis |
| `mcp_avatar_swarm_tools.py` | `python bin/devtools/nks/mcp_avatar_swarm_tools.py` | Ops |
| `register_cognitive_nodes.py` | `python bin/devtools/workspace/register_cognitive_nodes.py` | Setup |
| `doc_state_updater.py` | `python bin/devtools/governance/doc_state_updater.py` | Docs |
| `docs_alignment/cli.py` | `python bin/devtools/docs_alignment/cli.py` | Docs |
| `hooks/yaml_metadata_hook.py` | *(pre-commit)* | Hooks |
| `hooks/hardcoded_path_hook.py` | *(pre-commit)* | Hooks |
| `hooks/code_quality_hook.py` | *(pre-commit)* | Hooks |
| `ops/run_bos.py` | `python bin/ops/run_bos.py` | Ops |
| `ops/start_passive_workers.py` | `python bin/ops/start_passive_workers.py` | Ops |
| `ops/scale_swarm.sh` | `bash bin/ops/scale_swarm.sh` | Ops |

---

## Environment Variables

```bash
# B-OS daemon host/port (api_client.py respects both)
export BOS_API_PORT=7420                          # port only (default: 7420)
export BOS_DAEMON_URL=http://127.0.0.1:7420       # full URL override

# Repo root (auto-set by bos-dev; required by many scripts)
export BOS_ROOT=/path/to/SharedBrain

# Enable verbose debug output in bos_cli
export BOS_DEBUG=1
```

---

## See Also

- [`docs/50-reference/52-devtools-catalog.md`](../docs/50-reference/52-devtools-catalog.md) — full devtools catalog
- [`docs/`](../docs/) — system documentation
- [`nucleus/`](../nucleus/) — B-OS core
- [`organs/`](../organs/) — B-OS organ implementations
