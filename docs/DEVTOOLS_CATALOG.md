# 🛠️ SharedBrain B-OS Devtools Catalog

> **Navigation guide for `bin/devtools/`** — 50+ scripts organized by category.
> Quick entry point: `bin/bos-dev --help`

---

## Table of Contents

- [Code Quality & Linting](#code-quality--linting)
- [Architecture & Governance](#architecture--governance)
- [Analysis & Reporting](#analysis--reporting)
- [Testing & Benchmarking](#testing--benchmarking)
- [Setup & Metadata Management](#setup--metadata-management)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Docs Alignment](#docs-alignment)
- [One-time Fixers](#one-time-fixers)
- [Migration Scripts](#migration-scripts)
- [Unified Entry Point](#unified-entry-point)

---

## Code Quality & Linting

| Tool | Command | Purpose |
|------|---------|---------|
| `convert_print_to_log.py` | `python bin/devtools/convert_print_to_log.py` | Convert `print()` statements to structured `logging` calls across the codebase |
| `repair_metadata_wrappers.py` | `python bin/devtools/repair_metadata_wrappers.py` | Repair malformed YAML metadata wrapper blocks |
| `force_wrap_leading_to_docstring.py` | `python bin/devtools/force_wrap_leading_to_docstring.py` | Force-wrap leading comment blocks into proper docstrings |
| `merge_post_doc_leading.py` | `python bin/devtools/merge_post_doc_leading.py` | Merge post-docstring leading blocks into the docstring |
| `wrap_leading_block.py` | `python bin/devtools/wrap_leading_block.py` | Wrap bare leading blocks in Python files |
| `fix_ssot_links.sh` | `bash bin/devtools/fix_ssot_links.sh` | Fix broken Single Source of Truth cross-reference links |

---

## Architecture & Governance

| Tool | Command | Purpose |
|------|---------|---------|
| `architecture_review.py` | `python bin/devtools/architecture_review.py --help` | Analyse architecture quality; checks naming, coupling, layer violations |
| `architecture_consolidation.py` | `python bin/devtools/architecture_consolidation.py --help` | Run full SharedBrain B-OS architecture consolidation pipeline |
| `architecture_cleanup.py` | `python bin/devtools/architecture_cleanup.py` | Perform architecture cleanup operations |
| `parallel_architecture_consolidation.py` | `python bin/devtools/parallel_architecture_consolidation.py` | Parallelised version of architecture consolidation |
| `verify_consolidation.py` | `python bin/devtools/verify_consolidation.py` | Verify results of a consolidation run |
| `compile_rules.py` | `python bin/devtools/compile_rules.py` | Unified constraint compiler — parses `nucleus/Z-Core/L2-Law/` Markdown files |
| `rule_validator.py` | `python bin/devtools/rule_validator.py --help` | Validate rules against the compiled constraint set |
| `rule_models.py` | *(library — import only)* | Rule data models; not a CLI tool |
| `sync_ssot.py` | `python bin/devtools/sync_ssot.py --help` | Synchronise Single Source of Truth documents |
| `authority_audit.py` | `python bin/devtools/authority_audit.py --help` | Full authority-chain audit across all organs |
| `distill_legacy_laws.py` | `python bin/devtools/distill_legacy_laws.py` | Distil legacy law files into structured YAML format |

### Governance Subdirectory (`governance/`)

| Tool | Command | Purpose |
|------|---------|---------|
| `governance/governance.py` | `python bin/devtools/governance/governance.py` | Top-level governance check orchestrator |
| `governance/orchestrator.py` | `python bin/devtools/governance/orchestrator.py` | Governance pipeline orchestrator |
| `governance/adr_manager.py` | `python bin/devtools/governance/adr_manager.py` | Architecture Decision Record manager |
| `governance/debt_prioritizer.py` | `python bin/devtools/governance/debt_prioritizer.py` | Prioritise and report on technical debt |
| `governance/architecture_compliance.py` | `python bin/devtools/governance/architecture_compliance.py` | Check architecture compliance against constitutional rules |
| `governance/architecture_validator.py` | `python bin/devtools/governance/architecture_validator.py` | Validate individual architecture components |
| `governance/scan_naming_conventions.py` | `python bin/devtools/governance/scan_naming_conventions.py` | Scan for naming convention violations |
| `governance/fix_hardcoded_paths.py` | `python bin/devtools/governance/fix_hardcoded_paths.py` | Fix hardcoded paths found by `scan_hardcoded_paths.py` |
| `governance/fix_metadata_comprehensive.py` | `python bin/devtools/governance/fix_metadata_comprehensive.py` | Comprehensive YAML metadata auto-fixer |

---

## Analysis & Reporting

| Tool | Command | Purpose |
|------|---------|---------|
| `health_dashboard.py` | `python bin/devtools/health_dashboard.py [--db-path PATH]` | Live TUI dashboard — metabolism, immune log, neural traces (requires Textual) |
| `nks_dashboard.py` | `python bin/devtools/nks_dashboard.py --help` | TUI dashboard for NKS call graphs and impact analysis |
| `impact_tracker.py` | `python bin/devtools/impact_tracker.py --help` | Measure and trace impact diffusion across cognitive nodes |
| `workspace_mapper.py` | `python bin/devtools/workspace_mapper.py [--root DIR]` | Scan `~/Workspace` for all projects; build cognitive graph JSON + Markdown |
| `benchmark_nks.py` | `python bin/devtools/benchmark_nks.py --help` | Measure and validate Enhanced NKS performance |
| `scan_hardcoded_paths.py` | `python bin/devtools/scan_hardcoded_paths.py --help` | Scan Python source for hardcoded absolute paths |
| `scan_organs_metadata.py` | `python bin/devtools/scan_organs_metadata.py [--verbose] [--fix]` | Scan all `organs/` `.md` files for YAML metadata compliance |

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
| `fix_organs_metadata.py` | `python bin/devtools/fix_organs_metadata.py` | Batch-fix organs YAML metadata |
| `fix_zcore_metadata.py` | `python bin/devtools/fix_zcore_metadata.py` | Batch-fix Z-Core YAML metadata |
| `convert_configs.py` | `python bin/devtools/convert_configs.py` | Convert legacy config files to current schema |
| `doc_state_updater.py` | `python bin/devtools/doc_state_updater.py --help` | Update State Document fields programmatically |
| `mark_task_in_progress.py` | `python bin/devtools/mark_task_in_progress.py` | Mark a task as `in_progress` in the task registry |
| `total_phagocytosis.py` | `python bin/devtools/total_phagocytosis.py --help` | Organ absorption (phagocytosis) pipeline |
| `mcp_avatar_swarm_tools.py` | `python bin/devtools/mcp_avatar_swarm_tools.py` | MCP Avatar Swarm utility tools |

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

## One-time Fixers

> These scripts are **idempotent surgical fixers** for specific historical issues.
> Run once, then archive. Do **not** run repeatedly in CI.

### Root-level Fixers

| Tool | Purpose |
|------|---------|
| `fix_api_gateway_tasks.py` | Fix API gateway task registration |
| `fix_duplicate_classes.py` | Resolve duplicate class definitions |
| `fix_economy_leverage.py` | Fix economy leverage calculations |
| `fix_evolver_archetype.py` | Fix evolver archetype wiring |
| `fix_scrambled_imports.py` | Repair scrambled import ordering |
| `fix_uri_router_final.py` | Final URI router fix |

### `fixers/` Subdirectory

| Tool | Purpose |
|------|---------|
| `fix_all_tests.py` | Bulk-fix test suite issues |
| `fix_ruff.py` | Apply ruff auto-fixes |
| `fix_arena_review.py` | Fix arena review pipeline |
| `fix_d_gateway.py` | Fix D-Gateway wiring |
| `fix_fact_graph_async_contract.py` | Fix async contract in fact graph |
| `fix_fact_graph_robust.py` | Robustness fixes for fact graph |
| `fix_init_false.py` | Fix incorrect `__init__` False defaults |
| `fix_intent_digestor_meta_evolve.py` | Fix intent digestor meta-evolution |
| `fix_meta_evolve_for_symphony.py` | Fix meta-evolution for Symphony |
| `fix_semantic_orchestrator.py` | Fix semantic orchestrator |
| `fix_symphony_master.py` | Fix Symphony master node |
| `fix_test_db_schema.py` | Fix test DB schema |
| `fix_test_intent_digestor.py` | Fix intent digestor tests |
| `fix_test_sem_orch.py` | Fix semantic orchestrator tests |
| `fix_test_vision_digestor.py` | Fix vision digestor tests |
| `fix_test_vision_digestor_strategy.py` | Fix vision digestor strategy tests |
| `fix_uri_router_token.py` | Fix URI router token handling |
| `fix_uri_router_v2.py` | URI router v2 fix |
| `fix_uri_router_v3.py` | URI router v3 fix |
| `fix_worker_abstraction_force_graph.py` | Fix worker abstraction force graph |
| `migrate_microkernel_organs.py` | Migrate organs to microkernel layout |

---

## Migration Scripts

> Located in `bin/devtools/migration/`. Used during major structural migrations.

| Tool | Purpose |
|------|---------|
| `fix_all_authority_issues.py` | Resolve all authority chain issues |
| `fix_db_schema.py` | Migrate DB schema |
| `fix_mcp_ack.py` | Fix MCP acknowledgement protocol |
| `fix_cli_worker_hci.py` | Fix CLI worker HCI layer |
| `fix_cli_worker_metabolism.py` | Fix CLI worker metabolism wiring |
| `fix_final_import.py` | Final import resolution pass |
| `fix_import_metabolism.py` | Fix metabolism import ordering |
| `fix_import_metabolism2.py` | Second pass of metabolism import fix |
| `fix_mcp_memory.py` | Fix MCP memory organ |
| `fix_orchestrator_dynamic_spawn.py` | Fix dynamic spawn in orchestrator |
| `fix_orchestrator_memory.py` | Fix orchestrator memory management |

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

## Adding a New Devtool

1. Create `bin/devtools/<name>.py` with a YAML metadata header.
2. Add `argparse` support so `python bin/devtools/<name>.py --help` works.
3. Add it to the appropriate section in this catalog.
4. If it belongs in `bos-dev`, add the subcommand to `bin/bos-dev`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidance.
