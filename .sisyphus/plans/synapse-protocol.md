---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: .sisyphus/INDEX.md
Deliverables: '> - `RFC_SYNAPSE_PROTOCOL_v1.md` (Protocol Definition)'
Mechanism: Synapse Protocol (Source <-> Snapshot binding).
Metadata: YAML Frontmatter `Synapse` field.
Performance: '`time git commit` < 5s for 10 files'
Safety: Never overwrite data without conflict check.
Speed: Git hook must be invisible to user (<5s).
Framework: '`pytest` (or standard `unittest` if no deps allowed)'
Category: '`writing`'
Skills: '[`git-master`, `bash`]'
TDD: '`python3 -m unittest tests/test_synapse.py` passes (Create tests first!)'
QA: Scenario 2 (Conflict Detection) passes via `git commit`
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Synapseprotocol ≝ { ... }
```



# Plan: Synapse Protocol Implementation

## TL;DR

> **Quick Summary**: Implement **Synapse Protocol**, a mechanism for **Single Source of Truth (SSOT)** with holographic entanglement. It allows Agents to create **Snapshots** of core files in their working context, which remain **bidirectionally bound** to the **Source** files via a metadata link.
>
> **Deliverables**:
> - `RFC_SYNAPSE_PROTOCOL_v1.md` (Protocol Definition)
> - `10-support/01-scripts/synapse_tool.py` (Core CLI Tool)
> - `10-support/01-scripts/pre-commit` (Git Hook)
> - `04-governance/02-standards/soul-interface.md` (Updated Governance)
>
> **Estimated Effort**: Medium
> **Parallel Execution**: NO - Sequential (Protocol -> Tool -> Governance)
> **Critical Path**: RFC -> Tool Logic -> Git Hook -> Governance

---

## Context

### Original Request
User wants to establish a "Single Source of Truth" mechanism where files can have snapshots that are bidirectionally bound to the source.

### Interview Summary
**Key Decisions**:
- **Mechanism**: Synapse Protocol (Source <-> Snapshot binding).
- **Metadata**: YAML Frontmatter `Synapse` field.
- **Binding Modes**:
    - `Strict`: Read-only, exact match required.
    - `Loose`: Read-only, drift allowed (with warning).
    - `TwoWay`: Bidirectional sync (Push/Pull).
- **Conflict Resolution**: Manual only. System detects and blocks; user resolves.
- **Performance**: Git hook max 5s runtime.

### Metis Review
**Identified Gaps** (addressed):
- **Circular Dependencies**: Added graph detection logic.
- **Conflict Resolution**: Defined "Fail Fast" policy.
- **Performance**: Added `.synapse/index.json` indexing and 5s timeout.
- **Edge Cases**: Defined behavior for binary files (skip), deleted sources (orphan), and large files (>10MB limit).

---

## Work Objectives

### Core Objective
Establish a robust, automated mechanism for maintaining Single Source of Truth across the SharedBrain file system.

### Concrete Deliverables
- [ ] `06-context/01-rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md`
- [ ] `10-support/01-scripts/synapse_tool.py`
- [ ] `.git/hooks/pre-commit` (symlinked from `10-support/01-scripts/pre-commit`)
- [ ] `04-governance/02-standards/soul-interface.md` (Updated)

### Definition of Done
- [ ] RFC approved and merged to `04-governance/03-protocols/`.
- [ ] `synapse_tool.py` passes all unit tests (circular dep, conflict, sync).
- [ ] Git hook successfully blocks invalid commits and allows valid ones.
- [ ] Performance test shows hook runtime < 5s for 100 files.

### Must Have
- **Bidirectional Sync**: `TwoWay` mode must work reliably.
- **Safety**: Never overwrite data without conflict check.
- **Speed**: Git hook must be invisible to user (<5s).

### Must NOT Have (Guardrails)
- **No Auto-Merge**: System never guesses how to resolve conflicts.
- **No Binary Support**: Text files only for v1.
- **No External DB**: All metadata stored in `.synapse/index.json` or file frontmatter.

---

## Verification Strategy (MANDATORY)

> **UNIVERSAL RULE: ZERO HUMAN INTERVENTION**
> ALL tasks in this plan MUST be verifiable WITHOUT any human action.

### Test Decision
- **Infrastructure exists**: NO (Python script)
- **Automated tests**: YES (TDD)
- **Framework**: `pytest` (or standard `unittest` if no deps allowed)

### Agent-Executed QA Scenarios

#### Scenario 1: TwoWay Sync (Happy Path)
```
Scenario: TwoWay Sync updates Source from Snapshot
  Tool: Bash
  Preconditions: Source A.md exists, Snapshot B.md bound to A (TwoWay)
  Steps:
    1. Modify B.md (append " update")
    2. Run: python3 synapse_tool.py push B.md
    3. Assert: A.md contains " update"
    4. Assert: B.md metadata updated (LastSync)
  Expected Result: Source updated, consistency restored
  Evidence: File content check
```

#### Scenario 2: Conflict Detection
```
Scenario: Push blocked when Source changed independently
  Tool: Bash
  Preconditions: Source A.md, Snapshot B.md bound (TwoWay)
  Steps:
    1. Modify A.md (append " source change")
    2. Modify B.md (append " snapshot change")
    3. Run: python3 synapse_tool.py push B.md
    4. Assert: Exit code non-zero
    5. Assert: Output contains "CONFLICT"
  Expected Result: Operation blocked, data preserved
  Evidence: Terminal output
```

#### Scenario 3: Circular Dependency
```
Scenario: Bind detects cycle
  Tool: Bash
  Preconditions: A->B bound
  Steps:
    1. Run: python3 synapse_tool.py bind --source B.md --snapshot A.md
    2. Assert: Exit code non-zero
    3. Assert: Output contains "Circular dependency"
  Expected Result: Binding rejected
  Evidence: Terminal output
```

---

## Execution Strategy

### Wave 1: Protocol & Core Logic
- Task 1: Create RFC
- Task 2: Implement `synapse_tool.py` (Core Logic)

### Wave 2: Integration & Governance
- Task 3: Implement Git Hook
- Task 4: Update Governance Docs

---

## TODOs

- [ ] 1. Define Synapse Protocol (RFC)

  **What to do**:
  - Create `06-context/01-rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md`.
  - Define Metadata Schema (YAML Frontmatter).
  - Define Binding Modes (Strict, Loose, TwoWay).
  - Define Conflict Resolution Policy (Manual).

  **Recommended Agent Profile**:
  - **Category**: `writing`
  - **Skills**: [`git-master`]

  **Acceptance Criteria**:
  - [ ] File exists: `06-context/01-rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md`
  - [ ] Content contains "Synapse:" metadata definition
  - [ ] Content contains "Binding Modes" section

- [ ] 2. Implement Synapse Tool (Core Logic)

  **What to do**:
  - Create `10-support/01-scripts/synapse_tool.py`.
  - Implement classes: `SynapseManager`, `FileHandler`, `ConflictDetector`.
  - Implement CLI commands: `bind`, `check`, `push`, `pull`, `status`.
  - Implement `.synapse/index.json` management.

  **Recommended Agent Profile**:
  - **Category**: `ultrabrain`
  - **Skills**: [`python`]

  **Acceptance Criteria**:
  - [ ] `python3 synapse_tool.py --help` returns 0
  - [ ] **TDD**: `python3 -m unittest tests/test_synapse.py` passes (Create tests first!)
  - [ ] **QA**: Scenario 1 (TwoWay Sync) passes
  - [ ] **QA**: Scenario 3 (Circular Dependency) passes

- [ ] 3. Implement Git Hook

  **What to do**:
  - Create `10-support/01-scripts/pre-commit`.
  - Script logic:
    1. Get list of staged files.
    2. Filter for files with `Synapse:` header.
    3. Call `synapse_tool.py check <file>`.
    4. If check fails, abort commit.
  - Install hook: `ln -s ... .git/hooks/pre-commit`.

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: [`git-master`, `bash`]

  **Acceptance Criteria**:
  - [ ] Hook file is executable
  - [ ] **QA**: Scenario 2 (Conflict Detection) passes via `git commit`
  - [ ] **Performance**: `time git commit` < 5s for 10 files

- [ ] 4. Update Governance & Rollout

  **What to do**:
  - Update `04-governance/02-standards/soul-interface.md`: Add Synapse check to `Deliver` phase.
  - Create `04-governance/03-protocols/synapse-protocol.md` (Finalize RFC).
  - Update `10-support/INDEX.md` to include new tool.

  **Recommended Agent Profile**:
  - **Category**: `writing`

  **Acceptance Criteria**:
  - [ ] `soul-interface.md` contains "Synapse Check"
  - [ ] `synapse-protocol.md` exists
