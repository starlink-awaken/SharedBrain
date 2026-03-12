# ADR-010: Z-Core Freeze Enforcement

**Status**: ACTIVE
**Date**: 2026-03-12
**Author**: P8 Audit Team

## Context
Z-Core has accumulated 28 commits despite a declared zero-tolerance policy
("No Z-Core edits without RFC + @Prime approval"). The pre-commit hook in
`.git/hooks/pre-commit` now enforces this at commit time.

## Decision
- All Z-Core edits are BLOCKED by pre-commit hook
- Exception: commits with `RFC-NNN:` in message (manual bypass via --no-verify requires @Prime)
- Technical debt: 28 historical violations are acknowledged; future edits require formal RFC

## Consequences
- Architecture score improvement: removes ongoing governance breach
- Z-Core stability guaranteed going forward
- New features requiring Z-Core changes must go through RFC process first
