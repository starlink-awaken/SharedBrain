---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 🛠️ SharedBrain B-OS Devtools Catalog

> **Navigation guide for `bin/devtools/`** — organized by category.
> Quick entry point: `bin/bos-dev --help`

---

## Table of Contents

- [B-OS Runtime](#b-os-runtime)
- [Unified Entry Point](#unified-entry-point)
- [Code Quality & Linting](#code-quality--linting)
- [Architecture & Governance](#architecture--governance)
- [Analysis & Reporting](#analysis--reporting)
- [Testing & Benchmarking](#testing--benchmarking)
- [Setup & Metadata Management](#setup--metadata-management)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Docs Alignment](#docs-alignment)

---

## B-OS Runtime

Core entry points and runtime components.

### CLI Entry Point

| Component | Path | Purpose |
|-----------|------|---------|
| `bos` | `bin/bos` | Bash wrapper — resolves Python and delegates to `bos_cli.main` |
| `bos-dev` | `bin/bos-dev` | Unified developer entry point (lint, test, check, health, …) |

### `bin/bos_cli/` — CLI Client

| File | Purpose |
|------|---------|
| `bos_cli/main.py` | Command implementations (`status`, `call`, …) |
| `bos_cli/api_client.py` | HTTP client for the daemon REST API (`BOS_DAEMON_URL`, `BOS_API_PORT`) |
| `bos_cli/ui.py` | TUI helper utilities |

### `bin/bos_daemon/` — Daemon Shim

| File | Purpose |
|------|---------|
| `bos_daemon/main.py` | Re-exports the FastAPI `app` from kernel `infrastructure.bos_daemon.api` |
| `bos_daemon/swarm_standby.py` | Re-exports the swarm starter from kernel `infrastructure.bos_daemon.swarm` |

### `bin/ops/` — Operational Scripts

| Tool | Command | Purpose |
|------|---------|---------|
| `ops/bos_monitor.py` | `python bin/ops/bos_monitor.py` | CLI monitoring & system diagnostics |
| `ops/run_bos.py` | `python bin/ops/run_bos.py` | System ignition — bootstraps full B-OS |
| `ops/start_passive_workers.py` | `python bin/ops/start_passive_workers.py` | Spawn passive worker agents |
| `ops/scale_swarm.sh` | `bash bin/ops/scale_swarm.sh` | Scale the swarm horizontally |
| `ops/run-tests.sh` | `bash bin/ops/run-tests.sh` | Test execution script |
| `ops/generate-test-report.sh` | `bash bin/ops/generate-test-report.sh` | CI test report generator |

---

## Unified Entry Point

The fastest way to run common devtools tasks:

```bash
bin/bos-dev --help
```

| Subcommand | What It Does |
|-----------|-------------|
| `bos-dev lint` | Run `ruff check --fix` across the codebase |
| `bos-dev test` | Run unit tests with `pytest tests/unit/` |
| `bos-dev check` | Run governance/architecture review |
| `bos-dev health` | Launch the live TUI health dashboard |
| `bos-dev audit` | Run full authority-chain audit |
| `bos-dev scan` | Scan for hardcoded paths |
| `bos-dev validate` | Validate rules against constraint set |
| `bos-dev catalog` | Print link to this catalog |

---

## Code Quality & Linting

| Tool | Command | Purpose |
|------|---------|---------|
| `scan_hardcoded_paths.py` | `bin/bos-dev scan` | Scan Python source for hardcoded absolute paths (AST-based) |
| `convert_print_to_log.py` | `python bin/devtools/convert_print_to_log.py` | Convert `print()` statements to structured `logging` calls |
| `repair_metadata_wrappers.py` | `python bin/devtools/repair_metadata_wrappers.py` | Repair malformed YAML metadata wrapper blocks |
| `force_wrap_leading_to_docstring.py` | `python bin/devtools/force_wrap_leading_to_docstring.py` | Force-wrap leading comment blocks into proper docstrings |
| `merge_post_doc_leading.py` | `python bin/devtools/merge_post_doc_leading.py` | Merge post-docstring leading blocks into the docstring |
| `wrap_leading_block.py` | `python bin/devtools/wrap_leading_block.py` | Wrap bare leading blocks in Python files |
| `sync_ssot.py` | `python bin/devtools/sync_ssot.py --help` | Synchronise Single Source of Truth documents |
| `fix_ssot_links.sh` | `bash bin/devtools/fix_ssot_links.sh` | Fix broken SSOT cross-reference links |

---

## Architecture & Governance

| Tool | Command | Purpose |
|------|---------|---------|
| `architecture_review.py` | `bin/bos-dev check` | Analyse architecture quality; checks naming, coupling, layer violations |
| `architecture_consolidation.py` | `python bin/devtools/architecture_consolidation.py --help` | Run full B-OS architecture consolidation pipeline |
| `parallel_architecture_consolidation.py` | `python bin/devtools/parallel_architecture_consolidation.py` | Parallelised architecture consolidation |
| `verify_consolidation.py` | `python bin/devtools/verify_consolidation.py` | Verify results of a consolidation run |
| `compile_rules.py` | `python bin/devtools/compile_rules.py` | Unified constraint compiler — parses `nucleus/Z-Core/L2-Law/` Markdown |
| `rule_validator.py` | `bin/bos-dev validate` | Validate rules against the compiled constraint set |
| `rule_models.py` | *(library — import only)* | Rule data models; not a CLI tool |
| `authority_audit.py` | `bin/bos-dev audit` | Full authority-chain audit across all organs |
| `distill_legacy_laws.py` | `python bin/devtools/distill_legacy_laws.py` | Distil legacy law files into structured YAML |

### Governance Subdirectory (`governance/`)

| Tool | Command | Purpose |
|------|---------|---------|
| `governance/governance.py` | `bin/bos-dev check` | Top-level governance check orchestrator |
| `governance/orchestrator.py` | `python bin/devtools/governance/orchestrator.py` | Governance pipeline orchestrator |
| `governance/adr_manager.py` | `python bin/devtools/governance/adr_manager.py` | Architecture Decision Record manager |
| `governance/debt_prioritizer.py` | `python bin/devtools/governance/debt_prioritizer.py` | Prioritise and report on technical debt |
| `governance/architecture_compliance.py` | `python bin/devtools/governance/architecture_compliance.py` | Check compliance against constitutional rules |
| `governance/architecture_validator.py` | `python bin/devtools/governance/architecture_validator.py` | Validate individual architecture components |
| `governance/scan_naming_conventions.py` | `python bin/devtools/governance/scan_naming_conventions.py` | Scan for naming convention violations |
| `governance/fix_hardcoded_paths.py` | `python bin/devtools/governance/fix_hardcoded_paths.py` | Fix hardcoded paths found by scanner |
| `governance/fix_metadata_comprehensive.py` | `python bin/devtools/governance/fix_metadata_comprehensive.py` | Comprehensive YAML metadata auto-fixer |

### Architecture Cleanup Subdirectory (`architecture_cleanup/`)

| Tool | Command | Purpose |
|------|---------|---------|
| `architecture_cleanup.py` | `python bin/devtools/architecture_cleanup.py` | Phased architecture cleanup orchestrator |

---

## Analysis & Reporting

| Tool | Command | Purpose |
|------|---------|---------|
| `health_dashboard.py` | `bin/bos-dev health` | Live TUI dashboard — metabolism, immune log, neural traces (requires Textual) |
| `nks_dashboard.py` | `python bin/devtools/nks_dashboard.py --help` | TUI dashboard for NKS call graphs and impact analysis |
| `impact_tracker.py` | `python bin/devtools/impact_tracker.py --help` | Measure and trace impact diffusion across cognitive nodes |
| `workspace_mapper.py` | `python bin/devtools/workspace_mapper.py [--root DIR]` | Scan `~/Workspace` for all projects; build cognitive graph JSON + Markdown |
| `benchmark_nks.py` | `python bin/devtools/benchmark_nks.py --help` | Measure and validate Enhanced NKS performance |
| `scan_hardcoded_paths.py` | `python bin/devtools/scan_hardcoded_paths.py --help` | Scan Python source for hardcoded absolute paths |
| `scan_organs_metadata.py` | `python bin/devtools/scan_organs_metadata.py [--verbose] [--fix]` | Scan all `organs/` `.md` files for YAML metadata compliance |
| `mcp_avatar_swarm_tools.py` | `python bin/devtools/mcp_avatar_swarm_tools.py` | Swarm discovery, orchestration, and MCP Avatar utilities |

---

## Testing & Benchmarking

| Tool | Command | Purpose |
|------|---------|---------|
| `smart_test_runner.py` | `python bin/devtools/smart_test_runner.py --help` | NKS-powered smart test runner — selects only affected tests |
| `demo_smart_test_selector.py` | `python bin/devtools/demo_smart_test_selector.py` | Interactive demo for the smart test selector |
| `arena_engine.py` | `python bin/devtools/arena_engine.py` | Global benchmarking engine for B-OS agent performance |
| `arena_runner.py` | `python bin/devtools/arena_runner.py` | Run the arena engine pipeline |
| `trigger_arena_review.py` | `python bin/devtools/trigger_arena_review.py` | Trigger an on-demand arena review |
| `benchmark_nks.py` | `python bin/devtools/benchmark_nks.py --help` | NKS Benchmark Tool (also listed under Analysis) |

---

## Setup & Metadata Management

| Tool | Command | Purpose |
|------|---------|---------|
| `register_cognitive_nodes.py` | `python bin/devtools/register_cognitive_nodes.py` | Register cognitive nodes to the cognitive gateway |
| `convert_configs.py` | `python bin/devtools/convert_configs.py` | Convert legacy config files to current schema |
| `doc_state_updater.py` | `python bin/devtools/doc_state_updater.py --help` | Update State Document fields programmatically |
| `mark_task_in_progress.py` | `python bin/devtools/mark_task_in_progress.py` | Mark a task as `in_progress` in the task registry |
| `total_phagocytosis.py` | `python bin/devtools/total_phagocytosis.py --help` | Organ absorption (phagocytosis) pipeline |

---

## Pre-commit Hooks

> Located in `bin/devtools/hooks/`. Installed automatically via `.pre-commit-config.yaml`.

| Hook | File | Purpose |
|------|------|---------|
| YAML Metadata Validator | `hooks/yaml_metadata_hook.py` | Block commits with missing/malformed YAML metadata |
| Hardcoded Path Detector | `hooks/hardcoded_path_hook.py` | Block commits containing hardcoded absolute paths |
| Code Quality Gate | `hooks/code_quality_hook.py` | Run code-quality checks before every commit |

---

## Docs Alignment

> Located in `bin/devtools/docs_alignment/`. Keeps documentation in sync with implementation.

| Tool | Command | Purpose |
|------|---------|---------|
| `docs_alignment/cli.py` | `python bin/devtools/docs_alignment/cli.py` | CLI entry point for the docs-alignment pipeline |
| `docs_alignment/diff_analyzer.py` | *(library)* | Compute diffs between docs and implementation |
| `docs_alignment/doc_extractor.py` | *(library)* | Extract structured content from Markdown docs |
| `docs_alignment/impl_scanner.py` | *(library)* | Scan implementation files for docstring/API surface |

---

## Adding a New Devtool

1. Create `bin/devtools/<name>.py` with a YAML metadata header.
2. Add `argparse` support so `python bin/devtools/<name>.py --help` works.
3. Add it to the appropriate section in this catalog.
4. If it belongs in `bos-dev`, add the subcommand to `bin/bos-dev`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidance.
