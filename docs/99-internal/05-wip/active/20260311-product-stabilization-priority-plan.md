---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Layer: L4
Authority: docs/AGENTS.md
---

# Product Stabilization Priority Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** turn the current SharedBrain B-OS experience into a clearer, more reliable product by prioritizing first-user success, failure clarity, and trust in the most visible workflows.

**Architecture:** this plan treats product quality as a chain: user discovery, first success, failure recovery, repeat trust, and only then broader maintainability cleanup. Work is sequenced so user-facing wins happen before repo-wide modernization.

**Tech Stack:** Python 3.13, `bos_daemon`, `./bos` CLI, BOS-URI routing, pytest, Ruff, repo docs in `docs/`.

---

## Audience

- Product / architecture / governance leads
- Engineers working on onboarding, CLI, daemon, and test stability

## Scope

This plan expands the priority order identified in:

- [2026-03-11-product-user-gap-review.md](/Volumes/Model/Workspace/SharedBrain/docs/90-internal/governance/reports/2026-03-11-product-user-gap-review.md)
- [tech-debt-tracker.md](/Volumes/Model/Workspace/SharedBrain/docs/25-implementation/milestones/tech-debt-tracker.md)

## Priority Order

1. Canonical first-success workflow
2. Structured and actionable failure states
3. Contract-level integration coverage for visible user journeys
4. Test hermeticity and collection cleanup
5. Package topology and import-path convergence
6. Repo-wide lint/type modernization

## Phase A: First Success and Failure Clarity

### Task 1: Build the canonical first-success workflow

**Files:**
- Modify: `README.md`
- Modify: `docs/00-overview/02-quick-start.md`
- Modify: `docs/30-user-guides/33-cli-guide.md`
- Test: focused CLI/daemon smoke verification commands documented in the updated guides

- [ ] Define one realistic user outcome to lead with.
Suggested target: start daemon, submit one real task, inspect status/result, and confirm success.
- [ ] Rewrite `README.md` opening sections so product value appears before architecture depth.
- [ ] Rewrite `docs/00-overview/02-quick-start.md` so the first path is user-success-first, not platform-builder-first.
- [ ] Align `docs/30-user-guides/33-cli-guide.md` examples with the canonical first-success flow.
- [ ] Run the documented commands fresh and capture the actual expected output shape.
- [ ] Commit and push this phase.

**Acceptance criteria:**
- A new technical user can reach one meaningful outcome in under 5 minutes.
- The first path uses currently supported commands and contracts only.
- Architecture explanation comes after the first successful result.

### Task 2: Standardize product-grade failure states

**Files:**
- Modify: `bin/bos_cli/`
- Modify: `nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py`
- Modify: `organs/D-Execution/organs/execution_coordinator.py`
- Reference: `docs/25-implementation/milestones/tech-debt-tracker.md` (`TD-004`)
- Test: CLI/daemon unit and integration tests around error payloads

- [ ] Inventory the current user-visible failure classes: daemon unavailable, invalid URI, unsupported route, invalid payload, internal subsystem failure.
- [ ] Define one shared structured error shape for CLI and daemon responses.
- [ ] Write failing tests for each error class before implementation.
- [ ] Implement the minimal response normalization needed to satisfy the tests.
- [ ] Update user-facing docs with examples of the new failure format.
- [ ] Commit and push this phase.

**Acceptance criteria:**
- Users can distinguish setup errors from product errors.
- Agents can branch on structured fields instead of brittle string parsing.

## Phase B: Product Trust on Core Journeys

### Task 3: Protect visible user journeys with integration coverage

**Files:**
- Modify/Create: `tests/integration/`
- Reference: `docs/30-user-guides/33-cli-guide.md`
- Reference: `docs/25-implementation/milestones/tech-debt-tracker.md` (`TD-003`)

- [ ] Define the product contract for these workflows:
`bos status`, `bos task submit`, `bos task status`, `bos call`, `bos memory query`, `bos swarm radar`.
- [ ] Add one failing integration test per workflow.
- [ ] Implement only the code changes required to make the new contract tests pass.
- [ ] Add one “bad path” assertion for at least daemon unavailable and invalid payload.
- [ ] Run the focused integration suite and record the command in the worklog.
- [ ] Commit and push this phase.

**Acceptance criteria:**
- The most visible product entry points are protected by executable contract tests.
- A regression in these commands is caught before merge.

### Task 4: Remove test collection side effects and non-hermetic behavior

**Files:**
- Modify: `tests/unit/`
- Modify: `tests/integration/`
- Modify: targeted runtime modules that perform work at import time
- Reference: `docs/25-implementation/milestones/tech-debt-tracker.md` (`TD-021`, `TD-024`)

- [ ] Reproduce remaining collection-time failures and side effects in a focused command log.
- [ ] Convert import-time initialization to lazy initialization where it directly affects test collection.
- [ ] Remove or isolate background thread, quota, and runtime side effects during collection.
- [ ] Replace legacy `sys.path` top-level import patterns where they still break under current package layout.
- [ ] Re-run `pytest --collect-only` for unit and relevant integration suites until the collection signal is clean.
- [ ] Commit and push this phase.

**Acceptance criteria:**
- Collection does not trigger unexpected runtime work.
- Collection failures reflect real broken contracts, not environment roulette.

## Phase C: Engineering Leverage After Product Stability

### Task 5: Converge package topology and import rules

**Files:**
- Modify: `organs/`
- Modify: `nucleus/`
- Modify: `tests/`
- Reference: `docs/25-implementation/milestones/tech-debt-tracker.md` (`TD-021`, `TD-023`)

- [ ] Define the intended import model for runtime code and tests.
- [ ] Remove or isolate remaining alias/symlink/top-level import assumptions that block static analysis.
- [ ] Add targeted regression tests or validation commands for the chosen import model.
- [ ] Re-run the smallest meaningful static-analysis commands to prove improvement.
- [ ] Commit and push this phase.

**Acceptance criteria:**
- Test imports and runtime imports follow one coherent model.
- Whole-repo analysis is less blocked by path topology mismatches.

### Task 6: Pay down repo-wide lint and type debt

**Files:**
- Modify: targeted high-churn files in `organs/`, `nucleus/`, `bin/`
- Reference: `docs/25-implementation/milestones/tech-debt-tracker.md` (`TD-002`, `TD-022`)

- [ ] Prioritize modernization in high-change, user-adjacent modules first.
- [ ] Fix one cluster at a time: import hygiene, Python 3.13 updates, annotation cleanup, whitespace/style.
- [ ] Run Ruff and mypy only on the touched slice each time.
- [ ] Avoid mixing large-scale cleanup into user-facing behavior changes.
- [ ] Commit and push each cluster separately.

**Acceptance criteria:**
- Cleanup improves delivery speed rather than creating unrelated review noise.
- Static-analysis debt trends downward without destabilizing product work.

## Milestone View

### M1: First-user success

- `README.md` and Quick Start lead with one real workflow
- New users can reach a result quickly

### M2: Trustworthy failures

- Common failures are structured and actionable
- CLI and daemon failure formats converge

### M3: Protected user contracts

- Core product commands have integration coverage
- Collection signal is materially cleaner

### M4: Lower-cost maintenance

- Import/path topology is more coherent
- Lint/type cleanup can proceed without blocking product work

## Recommended Order of Execution

1. Task 1
2. Task 2
3. Task 3
4. Task 4
5. Task 5
6. Task 6

## Verification Strategy

- Documentation phases: run the documented commands fresh and verify outputs match the docs.
- Error-contract phases: unit tests plus at least one integration path per visible CLI/daemon error class.
- Stability phases: `pytest --collect-only` for targeted suites, then focused execution runs.
- Cleanup phases: `ruff check` and, where unblocked, targeted `mypy` on touched slices.

## Gaps and Assumptions

- This plan assumes the team wants to optimize for product adoption and operator trust before broad internal cleanup.
- It does not yet assign owners; that should happen when the team accepts the plan.
- It intentionally avoids whole-repo “fix everything” work until user-visible paths are more stable.
