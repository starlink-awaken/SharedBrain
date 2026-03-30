---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: Catalog of developer tooling and entrypoints for SharedBrain B-OS workflows.
Tags:
- reference
- devtools
- tooling
- workflows
---

## 0. 形式化摘要 ≝

```logic
Document(DevtoolsCatalog) :
    Define(Goal)    : 汇总项目开发工具与入口命令，降低工程操作成本
    Define(Scope)   : bos-dev、runtime entrypoints、检查工具与开发辅助脚本
□ (Devtools_Discoverable ↔ Contributors_can_find_the_right_tool_for_each_workflow)
Constraint: "[!!] Devtools catalog must point to live, maintained entrypoints"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要回答“项目里有什么开发工具”或“应该跑哪个命令”时，优先参考本页。
>
> **使用时机**:
> 1. 选择 lint/test/check/audit 工具时
> 2. 查找开发入口命令时
>
> **禁止行为**:
> - 不要把一次性脚本或 archive 工具列为首选入口

# 🛠️ SharedBrain B-OS Devtools Catalog

> **Navigation guide for `bin/devtools/`** — organized by category.
> Quick entry point: `bin/bos-dev --help`

## Unified Entry Point

Use `bin/bos-dev` as the primary entry point for developer workflows such as
linting, testing, health checks, and workspace diagnostics.

## B-OS Runtime

Core entry points and runtime components.

### CLI Entry Point

| Component | Path | Purpose |
|-----------|------|---------|
| `bos` | `bin/bos` | Bash wrapper — resolves Python and delegates to `bos_cli.main` |
| `bos-dev` | `bin/bos-dev` | Unified developer entry point (lint, test, check, health, …) |

## Architecture

The devtools surface spans four layers:

- runtime entry points in `bin/`
- dev-only utilities in `bin/devtools/`
- operational scripts in `bin/ops/`
- governance and metadata checks such as `bin/metadata_audit.py`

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
| `ops/bos_monitor.py` | `python -m bin.ops.bos_monitor` | CLI monitoring & system diagnostics |
| `ops/run_bos.py` | `python bin/ops/run_bos.py` | System ignition — bootstraps full B-OS |
| `ops/start_passive_workers.py` | `python bin/ops/start_passive_workers.py` | Spawn passive worker agents |
| `ops/scale_swarm.sh` | `bash bin/ops/scale_swarm.sh` | Scale the swarm horizontally |
| `ops/run-tests.sh` | `bash bin/ops/run-tests.sh` | Test execution script |
| `ops/generate-test-report.sh` | `bash bin/ops/generate-test-report.sh` | CI test report generator |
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

## Testing

Use the runtime and devtools entry points together:

- `bin/bos-dev test` for the unified developer test flow
- `bash bin/ops/run-tests.sh` for scripted batch execution
- `python bin/metadata_audit.py --strict` for metadata/topology validation

## Setup & Metadata Management

| Tool | Command | Purpose |
|------|---------|---------|
| `register_cognitive_nodes.py` | `python bin/devtools/register_cognitive_nodes.py` | Register cognitive nodes to the cognitive gateway |
| `convert_configs.py` | `python bin/devtools/convert_configs.py` | Convert legacy config files to current schema |
| `doc_state_updater.py` | `python bin/devtools/doc_state_updater.py --help` | Update State Document fields programmatically |
| `mark_task_in_progress.py` | `python bin/devtools/mark_task_in_progress.py` | Mark a task as `in_progress` in the task registry |
| `total_phagocytosis.py` | `python bin/devtools/total_phagocytosis.py --help` | Organ absorption (phagocytosis) pipeline |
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
