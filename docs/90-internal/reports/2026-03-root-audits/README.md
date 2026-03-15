---
Type: ReportIndex
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Updated: '2026-03-15'
Authority: docs/AGENTS.md
Layer: L4
Domain: reports
Summary: Root audit/report migration index for documents moved out of the repository root on 2026-03-15.
Tags:
- reports
- audits
- root-cleanup
- migration
---

# 2026-03 Root Audit Migration Index

This directory contains audit and report documents that were previously stored in the repository root and were moved here during the 2026-03-15 root cleanup.

## Moved audit and report documents

- `ARCHITECTURAL_AUDIT_2026-03-13.md`
- `ARCHITECTURAL_AUDIT_REPORT_2026.md`
- `CLI_TRUTH_FREEZE_AUDIT.md`
- `CODE_QUALITY_ANALYSIS.md`
- `DEBT_AUDIT_LIST.md`
- `DEBT_AUDIT_REPORT.md`
- `HEALTH_AUDIT_EVIDENCE.txt`
- `HEALTH_AUDIT_INDEX.md`
- `HEALTH_AUDIT_SUMMARY.md`
- `HEALTH_STATUS_METRICS_AUDIT_2026-03-14.md`
- `PHASE1_STABILITY_AUDIT.md`
- `PHASE1_STABILITY_REPORT.md`
- `TRUTH_FREEZE_AUDIT_2026-03-14.md`

## Related generated artifacts

The following machine-generated artifacts were moved to `output/reports/2026-03-root-audits/`:

- `coverage.json`
- `debt_audit_report.json`

## Notes

- `findings.md`, `progress.md`, and `task_plan.md` were intentionally left at the repository root because they are still used as active session/process artifacts.
- `bin/` and `conductor/` were intentionally excluded from this cleanup because they are being modified by other agents in the current workspace.
