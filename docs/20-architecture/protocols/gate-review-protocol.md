---
Type: Protocol
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Updated: '2026-03-14'
Layer: L2
Summary: Formal gate review protocol for phase completion and handoff quality control.
Tags:
- protocol
- governance
- review
- handoff
---

## 0. 形式化摘要 ≝

```logic
Document(GateReviewProtocol) :
    Define(Goal)    : 规范阶段结束前的 gate review 检查与交接门禁
    Define(Scope)   : phase 完成判定、handoff 质量控制与阻断条件
□ (Gate_Review_Clear ↔ Teams_can_prevent_false_done_handoffs)
Constraint: "[!!] Gate review protocol must preserve evidence-before-completion discipline"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及阶段门禁、交付验收或 handoff 质量控制时，参考本页。
>
> **使用时机**:
> 1. 定义 phase 完成条件时
> 2. 防止“看似完成、实际不可交付”的交接时
>
> **禁止行为**:
> - 不要在没有验证证据的情况下跳过 gate review

# Gate Review Protocol

The Gate Review is the formal checkpoint that must pass before a phase is
declared complete and work is handed to the next phase. It prevents
"technically done but actually broken" handoffs.

## When to Run

Run a Gate Review at the **end of every phase**, before:
- Merging the phase branch to `main`
- Triggering the Phase Handoff Protocol
- Declaring a workstream DONE in the Conductor state

## Standard Checklist

The `GateReviewProtocol.standard(phase_number)` factory produces 8 items:

| # | Item | Required | Notes |
|---|------|----------|-------|
| 1 | All workstreams status = DONE | ✅ | No WS left in `in_progress` or `pending` |
| 2 | Test suite: 0 failures | ✅ | `pytest` exit code 0 |
| 3 | Ruff: 0 errors | ✅ | `ruff check` exit code 0 |
| 4 | New tests added (delta > 0) | ✅ | Regression guard — every phase adds tests |
| 5 | Deliverable files created/modified | ✅ | At least one file per WS |
| 6 | No secrets committed | ✅ | `git log` + grep scan |
| 7 | Retrospective written | ⚪ | Optional but strongly encouraged |
| 8 | Principles extracted to AGENTS.md | ⚪ | Optional, follow-up from retro |

## Pass / Fail Criteria

**PASSED**: All **required** items have `passed = True`.

**FAILED**: Any required item has `passed = False` OR remains unchecked (`passed = None`).

An optional item that fails produces a warning (`⚠️`) but does not block the gate.

## Waiving an Item

Items can only be waived when:
1. The item is **optional** (required=False), or
2. A senior reviewer provides written justification recorded in `item.notes`

To waive programmatically:
```python
gate = GateReviewProtocol.standard(phase_number=3)
secrets_item = gate.checklist[5]
secrets_item.check(result=True, notes="WAIVED: clean-room environment, no secrets possible")
```

## Who Approves

The gate is approved by the **Conductor** (orchestrating agent or human PM).
For automated phases, the CI pipeline runs the checks and the Conductor
auto-approves if all required items pass.

For contested items, escalate to the **Committee** via a `DecisionAuthority`
vote (see `conductor/committee.py`).

## Usage Example

```python
from conductor.collaboration_protocol import GateReviewProtocol

gate = GateReviewProtocol.standard(phase_number=2)
gate.run_checks({
    "All workstreams status = DONE": True,
    "Test suite: 0 failures": True,
    "Ruff: 0 errors": True,
    "New tests added (delta > 0)": True,
    "Deliverable files created/modified": True,
    "No secrets committed": True,
})

print(gate.to_markdown())
assert gate.is_passing(), "Gate failed — do not proceed!"
```

## Gate Review Markdown Output

```
# Gate Review — Phase 2

✅ [required] All workstreams status = DONE
✅ [required] Test suite: 0 failures
✅ [required] Ruff: 0 errors
✅ [required] New tests added (delta > 0)
✅ [required] Deliverable files created/modified
✅ [required] No secrets committed
⬜ [optional] Retrospective written
⬜ [optional] Principles extracted to AGENTS.md

**Status:** ✅ PASSED
```
