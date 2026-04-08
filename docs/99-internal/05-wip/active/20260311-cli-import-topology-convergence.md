---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Layer: L4
Authority: docs/AGENTS.md
---

# CLI Import Topology Convergence Slice

## Goal

Define one coherent import model for user-adjacent CLI modules so package topology cleanup can proceed in small, verifiable slices instead of repo-wide rewrites.

## Intended Import Model

- `./bin/bos` remains the canonical user entry point and launches `python3 -m bin.bos_cli.main`.
- `bin.bos_cli.*` modules are package modules first, not standalone scripts.
- When a CLI module needs repository-root imports, it must use the shared bootstrap helper in `bin/bos_cli/bootstrap.py`.
- New CLI modules should not inline `Path(__file__).resolve().parents[2]` plus `sys.path.insert(...)`.
- Test code should import CLI modules through `bin.bos_cli.*`, not through top-level path hacks.

## Wave 3 Scope

This slice converges the following user-adjacent modules on the shared bootstrap:

- `bin/bos_cli/committee.py`
- `bin/bos_cli/conductor_cmd.py`
- `bin/bos_cli/harness.py`
- `bin/bos_cli/roles.py`
- `bin/bos_cli/status.py`
- `bin/bos_cli/tenant.py`
- `bin/bos_cli/workflow_cmd.py`

It also pays down a small adjacent lint cluster in `bin/bos_cli/migrate.py` to keep the touched CLI slice Ruff-clean.

## Validation Contract

- Topology guard: `python3 bin/validate_layer_isolation.py --strict`
- Focused CLI regressions:
  - `tests/unit/test_m10b_status_cli.py`
  - `tests/unit/test_p7_collab.py`
- Static analysis:
  - `python3 bin/metadata_audit.py --strict`
  - `ruff check bin/bos_cli`
  - targeted `mypy` on the touched CLI modules where import topology allows it

## Non-Goals

- This slice does not remove all repo-wide `sys.path` mutations.
- This slice does not solve hyphenated package names under `organs/D-*` for whole-repo static analysis.
- This slice does not convert legacy integration tests outside the user-adjacent CLI path.
