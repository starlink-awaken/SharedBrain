---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: CLI Experience & Hygiene Hardening (TRK-027-HYGIENE)

## Phase 1: Bootstrap Alignment (DEBT-006)
### Task 1.1: Refactor bin/bos entrypoint
- [x] Task: Update `bin/bos` to import `bin.bos_cli.main` and call its `main()` function directly. (bcd4dcc)
- [x] Sub-task: Verify that `PYTHONPATH` is still correctly propagated.
- [x] Sub-task: Confirm the elimination of the `RuntimeWarning`. (bcd4dcc)

### Task 1.2: Verification
- [x] Task: Conductor - User Manual Verification 'Phase 1: Bootstrap Alignment' (Protocol in workflow.md) (bcd4dcc)

## Phase 2: Uptime & Version UX (DEBT-007)
### Task 2.1: Enhance Uptime logic
- [x] Task: Modify `bin/bos_cli/daemon_cmd.py` to handle null uptime and implement local `psutil` fallback. (8c3c1de)
- [x] Sub-task: Implement a `format_duration` helper.
- [x] Sub-task: Add `rich` styling to the status output.

### Task 2.2: Implement Version Consistency Check
- [x] Task: Compare CLI version with Daemon version in `handle_daemon_status`. (8c3c1de)
- [x] Sub-task: Print a clear warning if a version mismatch is detected.

### Task 2.3: Verification
- [x] Task: Conductor - User Manual Verification 'Phase 2: Uptime - [ ] Task: Conductor - User Manual Verification 'Phase 2: Uptime & Version UX' (Protocol in workflow.md) Version UX' (Protocol in workflow.md) (8c3c1de)

## Phase 3: Cleanup & Closure
### Task 3.1: Final Regression & Documentation
- [ ] Task: Update `TECHNICAL_DEBT.md` to mark DEBT-006 and DEBT-007 as resolved.
- [ ] Sub-task: Run all CLI-related tests.

### Task 3.2: Verification
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Cleanup & Closure' (Protocol in workflow.md)
