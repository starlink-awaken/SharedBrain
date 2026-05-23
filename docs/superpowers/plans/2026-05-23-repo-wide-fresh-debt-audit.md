---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-23'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/superpowers/plans
Summary: Implementation plan for executing a repo-wide, signal-led fresh debt audit and producing the next convergence backlog.
Tags:
  - debt
  - audit
  - convergence
  - plan
---

# Repo-wide Fresh Debt Audit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute a repo-wide, signal-led debt audit that produces a fresh current-truth summary, a prioritized execution backlog, and an explicit defer list for the next convergence wave.

**Architecture:** Use current SSOT docs, recent convergence commits, gate baselines, compat/allowlist residue, and recurring hotspot files as the primary signals. Keep the audit bounded by clustering findings into 3-5 independently verifiable lanes, then materialize the selected backlog into session state instead of turning the audit into another umbrella implementation wave.

**Tech Stack:** Markdown, SQL session todos, git history, ripgrep, focused repo verification commands

---

## 🗺️ 位置与职责

本文件位于 `docs/superpowers/plans/`，用于把已批准的 fresh debt audit 设计拆成可执行的实施步骤。  
设计边界以 `docs/superpowers/specs/2026-05-23-repo-wide-fresh-debt-audit-design.md` 为准；本计划只负责如何执行审计与如何产出 backlog。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `docs/superpowers/specs/2026-05-23-repo-wide-fresh-debt-audit-design.md` | 已批准审计设计 | 需要核对目标、范围和产物时 |
| `docs/25-implementation/milestones/tech-debt-tracker.md` | 当前 debt SSOT | 需要核对 active residual truth 时 |
| `tests/unit/test_public_docs_quality.py` | docs/debt truth guardrail | 需要核对 tracker 叙事与 guard 一致性时 |
| `.copilot/session-state/7363a1fe-3142-4357-955e-6821f494980f/plan.md` | 会话级执行记录 | 需要同步审计进度与下一步时 |
| `todos` / `todo_deps`（session SQL） | backlog 物化层 | 需要登记下一波 debt lanes 时 |
| `git log`, `git status`, focused repo gates | 当前信号源 | 需要校准“当前真相”时 |

## File structure

- `docs/superpowers/plans/2026-05-23-repo-wide-fresh-debt-audit.md` — 本实施计划；定义审计执行顺序与产物。
- `docs/25-implementation/milestones/tech-debt-tracker.md` — 当前 debt SSOT；用于核对 active truth 与 residual 表述。
- `tests/unit/test_public_docs_quality.py` — docs truth guardrail；防止审计结论与现有 SSOT 断裂。
- `.copilot/session-state/7363a1fe-3142-4357-955e-6821f494980f/plan.md` — 会话态记录；用于写入 fresh audit 的进度和推荐 lane。
- Session SQL `todos` / `todo_deps` — 将审计输出的 next-wave backlog 物化成可执行 lane。

### Task 1: Refresh the signal inventory

**Files:**
- Modify: `/Users/xiamingxing/.copilot/session-state/7363a1fe-3142-4357-955e-6821f494980f/plan.md`
- Reference:
  - `docs/25-implementation/milestones/tech-debt-tracker.md`
  - `tests/unit/test_public_docs_quality.py`
  - recent `git log` / `git status`

- [ ] **Step 1: Capture the raw signal set**

```bash
git --no-pager log --oneline -12
git status --short
rg -n "nucleus\\.interfaces" tests docs
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

- [ ] **Step 2: Verify which signals are current truth vs historical residue**

Record in session `plan.md`:

```markdown
## Fresh audit signal snapshot

- Current gate baseline:
- Current active residual:
- Historical-only residue:
- Hotspot files/modules still worth lane consideration:
```

- [ ] **Step 3: Check that tracker truth and docs guardrails still align**

Run:

```bash
python3 -m pytest tests/unit/test_public_docs_quality.py -q --override-ini="addopts=" --tb=no
```

Expected: PASS, proving the active debt tracker narrative is internally consistent before generating new backlog lanes.

### Task 2: Derive and rank the candidate debt lanes

**Files:**
- Modify: `/Users/xiamingxing/.copilot/session-state/7363a1fe-3142-4357-955e-6821f494980f/plan.md`
- Reference:
  - `docs/superpowers/specs/2026-05-23-repo-wide-fresh-debt-audit-design.md`
  - `docs/25-implementation/milestones/tech-debt-tracker.md`

- [ ] **Step 1: Build the candidate lane table**

Use this exact structure in session `plan.md`:

```markdown
## Candidate lanes

| Lane | Objective | Truth impact | Blast radius | Verification | Convergence leverage |
|---|---|---|---|---|---|
| lane-name | ... | ... | ... | ... | ... |
```

- [ ] **Step 2: Keep only independently verifiable lanes**

Reject any candidate that cannot name at least one concrete verification path from:

```text
tests/unit
focused pytest
ruff check .
bin/metadata_audit.py --strict
bin/validate_layer_isolation.py --strict
bin/check_import_topology.py --include-organ-tests --check-env-mutations
```

- [ ] **Step 3: Select the next-wave backlog**

Reduce the table to **3-5 lanes maximum** and record:

```markdown
## Recommended next-wave backlog

1. lane-a
2. lane-b
3. lane-c
```

### Task 3: Materialize the backlog and close the audit

**Files:**
- Modify: `/Users/xiamingxing/.copilot/session-state/7363a1fe-3142-4357-955e-6821f494980f/plan.md`
- Modify: session SQL `todos` / `todo_deps`

- [ ] **Step 1: Convert the selected lanes into session todos**

Use SQL shaped like:

```sql
INSERT OR REPLACE INTO todos (id, title, description, status) VALUES
  ('fresh-audit-lane-a', 'Lane A title', 'Objective + likely files + verification path.', 'pending');
```

- [ ] **Step 2: Mark the audit umbrella todo complete**

Use SQL:

```sql
UPDATE todos
SET status = 'done'
WHERE id = 'repo-wide-fresh-debt-audit';
```

- [ ] **Step 3: Record the final audit outputs in session plan**

Append:

```markdown
## Fresh audit outputs

- Current Truth Summary:
- Execution Backlog:
- Defer List:
- Recommended first implementation lane:
```

- [ ] **Step 4: Commit the plan artifact**

```bash
git add docs/superpowers/plans/2026-05-23-repo-wide-fresh-debt-audit.md
git -c core.hooksPath=/dev/null commit -m "docs(plan): add repo-wide fresh debt audit plan"
```

## Self-review checklist

- [ ] The plan only covers the audit sub-project, not the whole debt umbrella.
- [ ] Every task maps to one of the spec’s three required outputs.
- [ ] The next-wave backlog is capped at 3-5 lanes.
- [ ] No step assumes new tools or ad-hoc validation surfaces.
- [ ] Session `plan.md` and session SQL are the only mutable audit result sinks besides this committed plan.
