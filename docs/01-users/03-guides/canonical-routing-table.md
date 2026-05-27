---
Type: Guide
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-15'
Authority: docs/README.md
Layer: L2
Summary: Canonical routing table for human docs entrypoints and historical compatibility paths.
Tags:
  - docs
  - routing
  - canonical
---

# Canonical Routing Table

This table is the canonical mapping for user-facing docs entrypoints.  
Use canonical targets in new docs; keep compatibility links only for migration windows.

| Surface | Canonical path | Compatibility path | Purpose |
|---|---|---|---|
| Project onboarding | `QUICKSTART.md` | `docs/01-users/01-getting-started/02-quick-start.md` | First-success onboarding flow |
| User docs hub | `docs/01-users/README.md` | `docs/30-user-guides/README.md` | User documentation entrypoint |
| CLI contract guide | `docs/01-users/03-guides/cli-guide.md` | `README.md` CLI snippets | Runtime command truth |
| Operations runbook | `docs/03-operations/runbook.md` | `docs/40-operations/46-runbook.md` | Operational procedures |
| Role + ecosystem packaging | `docs/01-users/03-guides/role-ecosystem-packaging.md` | `docs/FEATURES_OVERVIEW.md` role sections | Capability packaging and maturity |
| Releases hub | `docs/04-releases/README.md` | `CHANGELOG.md` | Release truth and machine-readable governance artifacts |

## Routing rules

1. New docs must link to canonical targets.
2. Compatibility paths may remain but must not become new SSOT references.
3. Governance truth artifacts under `docs/04-releases/_truth/` are machine-readable sources and should not be replaced by narrative docs.
