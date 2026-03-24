# SharedBrain Technical Debt Roadmap Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Freeze the MCP/API/health port contract, reduce import-topology debt, and prepare the CLI/orchestrator refactors without destabilizing the product surface.

**Architecture:** Work in three stages. First, lock canonical runtime truth with regression tests and document cleanup. Second, reduce `sys.path` bootstrapping debt from the highest-risk entrypoints. Third, split oversized orchestration and CLI registration surfaces behind compatibility-preserving seams.

**Tech Stack:** Python 3.13, pytest, Ruff, Markdown governance docs, `bin/bos` CLI, bos daemon infrastructure.

---

### Task 1: Freeze canonical port truth

**Files:**
- Modify: `docs/10-strategy/12-product-roadmap.md`
- Modify: `docs/10-strategy/13-operations-strategy.md`
- Modify: `docs/10-strategy/14-committee-resolution.md`
- Modify: `docs/20-architecture/38-technical-blueprint.md`
- Test: `tests/unit/test_docs_port_truthfulness.py`

**Step 1: Write the failing test**

Add a unit test that scans non-archive docs and fails if canonical docs still mention retired MCP port `7433`, excluding debt-tracking files that intentionally discuss cleanup history.

**Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/unit/test_docs_port_truthfulness.py -q --override-ini="addopts=" --timeout=60`
Expected: FAIL with a list of canonical docs still mentioning `7433`.

**Step 3: Write minimal implementation**

Replace `7433` with `7421` in current strategy and architecture docs so they match runtime defaults and deployment manifests.

**Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/unit/test_docs_port_truthfulness.py -q --override-ini="addopts=" --timeout=60`
Expected: PASS.

### Task 2: Reduce import-topology debt in primary entrypoints

**Files:**
- Modify: `bin/bos_cli/main.py`
- Modify: `bin/bos_cli/status.py`
- Modify: `bin/bos_cli/genesis.py`
- Modify: `bin/bos_cli/logos.py`
- Test: `tests/unit/bin/` import smoke coverage files as needed

**Step 1: Write the failing test**

Add or extend import-smoke tests so primary CLI entrypoints can be imported without bespoke `sys.path.insert` hacks beyond the shared bootstrap helper.

**Step 2: Run test to verify it fails**

Run targeted pytest commands for the new import-smoke tests.
Expected: FAIL on modules that still rely on local path mutation.

**Step 3: Write minimal implementation**

Move remaining ad-hoc bootstrap logic behind shared helpers and package imports. Preserve existing CLI behavior and flags.

**Step 4: Run test to verify it passes**

Run targeted pytest for the new smoke tests and existing CLI contract tests.
Expected: PASS.

### Task 3: Split CLI registration seams without changing commands

**Files:**
- Modify: `bin/bos_cli/main.py`
- Create/Modify: `bin/bos_cli/commands/` registry helpers where needed
- Test: `tests/unit/bin/test_bos_cli_ux.py`

**Step 1: Write the failing test**

Add a test that asserts command registration still exposes the current top-level CLI contract after refactor.

**Step 2: Run test to verify it fails**

Run the targeted test and confirm the failure reflects missing registration wiring.

**Step 3: Write minimal implementation**

Extract command registration groups from `main.py` into smaller helpers while preserving parser names, help text, and dispatch behavior.

**Step 4: Run test to verify it passes**

Run the targeted test file and `./bin/bos --help`.
Expected: PASS and unchanged command surface.

### Task 4: Decompose execution orchestration hotspots

**Files:**
- Modify: `organs/D-Execution/organs/agent_orchestrator.py`
- Create/Modify: focused collaborators under `organs/D-Execution/organs/services/` or `organs/D-Execution/organs/engine/`
- Test: `tests/unit/organs/D-Execution/` targeted orchestration tests

**Step 1: Write the failing test**

Add characterization tests around swarm dispatch, symphony execution, and handover boundaries before extraction.

**Step 2: Run test to verify it fails**

Run targeted orchestration tests and confirm failures are due to missing extracted collaborators.

**Step 3: Write minimal implementation**

Extract one responsibility slice at a time from `ArterialOrchestrator` while keeping public methods and return shapes stable.

**Step 4: Run test to verify it passes**

Run targeted orchestration tests plus relevant integration smoke.
Expected: PASS with no public API regression.

### Task 5: Keep debt visible

**Files:**
- Modify: `docs/25-implementation/active/20260311-stability-governance-program/README.md`
- Modify: `docs/plans/2026-03-23-technical-debt-roadmap.md`

**Step 1: Update status**

Record which slices have been completed and which remain open.

**Step 2: Re-run evidence**

Run the exact targeted test/lint commands used for the completed slice and paste the evidence into the active work log.
