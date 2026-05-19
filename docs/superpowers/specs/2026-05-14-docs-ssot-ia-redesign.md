---
Type: Spec
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Docs SSOT Information Architecture Redesign

## Problem

The docs tree mixed multiple dimensions in one place:

1. Human-facing and machine-facing guidance were not cleanly separated.
2. Result docs and process docs were blended, creating SSOT ambiguity.
3. Several index files contained stale routing and inconsistent standards.

## Design goals

- Align with open-source documentation expectations (clear entrypoints, role-based navigation, minimal ambiguity).
- Enforce SSOT hygiene (explicit topic-level truth sources and precedence).
- Separate human docs vs machine docs and result docs vs process docs.
- Keep migration minimal and backward-compatible.

## Selected approach

Use **information-architecture refactor at index/governance layer** first, without large file moves:

1. Rebuild top-level docs entrypoints and routing docs.
2. Introduce explicit 90-internal (result) vs 99-internal (process) split.
3. Normalize agent routing docs to machine-facing language and rules.
4. Fix high-value stale index content to align with actual filesystem.

## Scope implemented

- Rewrote `docs/README.md` as canonical human docs hub.
- Rewrote `docs/AGENTS.md` as machine-facing router with SSOT precedence.
- Added `docs/90-internal/README.md` (internal result docs index).
- Rewrote `docs/99-internal/README.md` (internal process docs index).
- Rewrote `docs/90-internal/AGENTS.md` to remove placeholder/TBD content.
- Rewrote `docs/01-users/README.md` and `docs/05-agents/README.md` to match open-source navigation patterns.
- Updated root `README.md` documentation section to reflect the new split.

## SSOT model after redesign

1. Runtime constraints: repo-root `AGENTS.md`
2. Docs routing constraints: `docs/AGENTS.md`
3. Topic SSOT docs (example: technical debt tracker)
4. Process docs (`99-internal` and peers) are non-SSOT unless promoted

## Promotion policy

When process docs become accepted outcomes:

1. Promote to result-doc location.
2. Keep process source as historical context.
3. Avoid dual truth by marking lifecycle state clearly.

## Validation gates

- Public docs quality unit tests.
- Relative-link integrity scan across `docs/`.
