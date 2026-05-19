---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: CLI Experience & Hygiene Hardening (TRK-027-HYGIENE)

## Overview
This track focuses on resolving the remaining minor UX issues and technical debt identified during the system walkthrough: **DEBT-006** (CLI Bootstrap Warnings) and **DEBT-007** (Uptime Formatting).

## Functional Requirements
### 1. Zero-Warning Bootstrap (DEBT-006)
- **Eliminate Warnings**: Modify `bin/bos` to use direct import and function execution instead of `runpy.run_module`, preventing `RuntimeWarning` from duplicated module presence.
- **Maintain Path Integrity**: Ensure `PYTHONPATH` logic remains robust during direct import.

### 2. Intelligent Uptime Display (DEBT-007)
- **Fix "Nones" Output**: Update `bin/bos_cli/daemon_cmd.py` to handle `None` values in the uptime field gracefully.
- **Fallback Logic**: If the Daemon RPC does not provide an uptime, attempt to probe the process creation time locally using `psutil`.
- **Styling**: Use `rich` to format the uptime string (e.g., human-readable duration instead of raw seconds).

### 3. Version Consistency
- **Sync Check**: Enhance `bos version` or daemon status to alert the user if the CLI version diverges from the running Daemon version.

## Non-Functional Requirements
- **Performance**: CLI startup time should remain < 200ms.
- **Dependencies**: No new external dependencies; use existing `psutil` and `rich`.

## Acceptance Criteria
- [ ] Running `bin/bos` no longer produces `RuntimeWarning`.
- [ ] `bin/bos daemon status` displays a human-readable duration (e.g., "2h 15m") instead of "Nones" or raw numbers.
- [ ] System identifies version mismatch between CLI and Daemon.

## Out of Scope
- Major architectural changes to the Daemon or Orchestrator.
- New CLI subcommands unrelated to status/version.
