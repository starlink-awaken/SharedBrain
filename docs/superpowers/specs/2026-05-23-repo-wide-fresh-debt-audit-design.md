# Repo-wide Fresh Debt Audit Design

## Summary

This spec defines a repo-wide, signal-led debt audit whose output is an execution-ready backlog rather than another broad narrative review. The audit will use current SSOT documents, recent convergence commits, active gate baselines, compat/allowlist residue, and recurring hotspot files to identify the next 3-5 debt lanes.

## Goal

Produce a fresh, implementation-oriented debt/convergence backlog for SharedBrain B-OS that reflects current runtime truth, debt truth, and gate truth.

## Scope

### In scope

- Repo-wide debt assessment across runtime, tests, docs, and governance surfaces
- Reconciliation of current debt tracker truth against current code and gate reality
- Identification and prioritization of the next executable debt lanes
- Explicit defer list for issues observed but not selected for the next wave

### Out of scope

- Direct implementation of the selected debt lanes
- Umbrella planning that tries to solve all identified debt in one wave
- New tooling, new gate categories, or bespoke audit infrastructure
- Opportunistic cleanup of unrelated local or workstation-specific artifacts

## Inputs

The audit should treat the following as authoritative or high-signal inputs:

1. `docs/25-implementation/milestones/tech-debt-tracker.md`
2. Recent convergence and debt-zeroing commits on `main`
3. Current gate baseline:
   - `tests/unit`
   - `ruff check .`
   - `bin/metadata_audit.py --strict`
   - `bin/validate_layer_isolation.py --strict`
   - `bin/check_import_topology.py --include-organ-tests --check-env-mutations`
4. Remaining compat/allowlist surfaces, especially `nucleus.interfaces` residue
5. Files or modules that have repeatedly appeared in recent debt-reduction waves

## Audit Method

The audit will use a **signal-led** method rather than a tracker-led or full historical re-audit.

### Why signal-led

- It is closer to current runtime and gate reality than simply inheriting tracker language.
- It avoids re-running an unbounded historical review when the repo has already undergone multiple convergence waves.
- It supports rapid conversion of findings into implementation-ready debt lanes.

## Architecture

The audit is structured as a bounded analysis pipeline with three outputs.

### Output 1 — Current Truth Summary

This section answers:

- What is the current overall repository state?
- What debt is still real now?
- What is still only historical residue?
- What is the current practical usability/risk profile?

### Output 2 — Execution Backlog

This is the main deliverable. Each candidate lane must include:

- objective
- impact surface
- likely files/modules
- verification method
- reason it should be prioritized now

The audit should produce **3-5 lanes maximum**.

### Output 3 — Out-of-scope / Defer List

This list prevents backlog sprawl by explicitly recording:

- observed issues not selected for the next wave
- reasons for deferral
- conditions that would justify promoting them later

## Prioritization Model

Each candidate lane should be ranked using the same criteria:

1. **Truth impact** — does it distort runtime truth, debt truth, or gate truth?
2. **Blast radius** — does it affect the main runtime path or multiple repository surfaces?
3. **Verification clarity** — can it be validated with existing focused tests or repo gates?
4. **Convergence leverage** — does it make later waves narrower, cleaner, or more deterministic?

## Lane Selection Rules

Only lanes that satisfy all of the following should enter the next-wave backlog:

- independently understandable
- independently verifiable
- not merely historical cleanup with no present leverage
- small enough to fit a focused wave without becoming an umbrella project

If a finding does not meet these rules, it belongs in the defer list instead.

## Process

1. Read the current SSOT, latest commits, and current worktree state.
2. Identify high-signal residual surfaces:
   - compat seams
   - allowlisted tests/docs residue
   - repeated hotspots
   - drift between tracker and code
3. Validate those surfaces against current gates and focused evidence.
4. Cluster findings into debt lanes rather than file-by-file observations.
5. Rank lanes and select only the next wave’s top candidates.

## Verification

The audit must rely only on existing repository verification surfaces:

- focused `pytest`
- `tests/unit`
- `ruff check .`
- `bin/metadata_audit.py --strict`
- `bin/validate_layer_isolation.py --strict`
- `bin/check_import_topology.py --include-organ-tests --check-env-mutations`
- existing docs guardrails

Any candidate lane without a clear verification path should not be promoted into the next implementation wave.

## Success Criteria

The audit is complete when:

1. The current debt picture reflects present code and gate reality.
2. The next wave is expressed as a small, prioritized backlog.
3. Each selected lane includes a concrete validation path.
4. Deferred issues are explicitly recorded so they do not silently re-expand scope.
5. There is a clear recommendation for which lane should become the next implementation plan.

## Recommended Next Step

After this spec is approved, create an implementation plan for the first selected lane from the fresh audit backlog rather than for the whole audit umbrella.
