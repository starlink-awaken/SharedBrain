---
Type: Protocol
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Updated: '2026-03-14'
Layer: L2
Summary: Retrospective protocol for extracting durable lessons from completed phases.
Tags:
- protocol
- retrospective
- learning
- governance
---

## 0. 形式化摘要 ≝

```logic
Document(RetrospectiveProtocol) :
    Define(Goal)    : 规范阶段结束后的结构化复盘与经验沉淀输出
    Define(Scope)   : retrospective sections、durable principles 与 AGENTS.md 回流
□ (Retro_Protocol_Clear ↔ Teams_can_convert_work_history_into_reusable_operating_principles)
Constraint: "[!!] Retrospectives must produce durable learning rather than narrative-only summaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务需要从已完成阶段提炼长期适用原则时，优先参考本页。
>
> **使用时机**:
> 1. 执行阶段复盘时
> 2. 将经验回流到 AGENTS.md / 规范体系时
>
> **禁止行为**:
> - 不要把 retrospective 退化为仅记录过程而不沉淀原则

# Retrospective Protocol

The Retrospective is the structured learning session run at the end of each
phase. Its primary output is a set of **durable principles** that flow back
into `AGENTS.md` so future agents benefit from hard-won lessons.

## The Four Sections

Every retrospective has exactly four sections, in this order:

| # | Section | Question |
|---|---------|---------|
| 1 | ✅ What Went Well | What should we repeat? What worked as intended? |
| 2 | ❌ What Went Poorly | What should we stop or fix? What caused friction? |
| 3 | 🤔 What Was Surprising | What did we not anticipate? |
| 4 | 📖 Principles Extracted | What timeless rules emerge from 1–3? |

Sections 1, 2, and 4 are **required** for `is_complete()` to return `True`.
Section 3 (Surprising) is optional but often the most valuable.

## Completeness Rule

```python
retro.is_complete()
# True only when went_well, went_poorly, AND principles are all non-empty
```

A retro with no principles is not complete — principles are the deliverable.

## How to Write Good Principles

Principles must be:
- **Timeless**: true regardless of the current phase context
- **Actionable**: a future agent can act on them without further clarification
- **Concise**: one sentence, imperative voice

**Bad**: "We should be more careful next time."
**Good**: "Always validate gate criteria programmatically before declaring a phase done."

Aim for 3–5 principles per phase. Fewer is better than many vague ones.

## Saving a Retrospective

```python
from conductor.collaboration_protocol import RetrospectiveProtocol

retro = RetrospectiveProtocol(
    phase_number=2,
    went_well=["TDD cycle kept defects near zero", "Clear WS ownership"],
    went_poorly=["Handoff spec was ambiguous at start"],
    surprising=["Protocol docs accelerated onboarding by 2x"],
    principles=[
        "Write the handoff spec before starting any workstream.",
        "Add protocol docs in the same phase that introduces the protocol.",
    ],
    facilitator="Conductor",
)

path = retro.save("docs/exec-plans/retros")
# → docs/exec-plans/retros/Phase-2-retro.md
```

## Principle Extraction → AGENTS.md

After saving the retro, run the extraction pipeline to inject principles into
`AGENTS.md` so all future agents inherit them:

```python
from conductor.collaboration_protocol import PrincipleExtractionProtocol

pep = PrincipleExtractionProtocol(source_retro=retro)
pep.apply(base_dir=".")
# → Appends new principles under "## Extracted Principles" in AGENTS.md
# → Deduplicates: principles already present are skipped
print(f"Added {len(pep.principles_added)} new principles")
```

### Deduplication

`PrincipleExtractionProtocol.apply()` checks whether each principle string
already appears anywhere in `AGENTS.md`. If it does, it is skipped. This
prevents bloat from re-running extraction after the first time.

### AGENTS.md Structure After Extraction

```markdown
## Extracted Principles

### Phase 2 Principles
- Write the handoff spec before starting any workstream.
- Add protocol docs in the same phase that introduces the protocol.

### Phase 3 Principles
- ...
```

## Full Phase-End Sequence

```python
# 1. Gate passes
gate = GateReviewProtocol.standard(2)
gate.run_checks({...})
assert gate.is_passing()

# 2. Handoff created
handoff = PhaseHandoffProtocol(from_phase=2, to_phase=3, ...)
handoff.accept("Conductor")

# 3. Retro written and saved
retro = RetrospectiveProtocol(phase_number=2, ...)
retro.save()

# 4. Principles extracted
PrincipleExtractionProtocol(retro).apply()
```

## Retrospective Cadence

| Phase size | Retro depth |
|-----------|-------------|
| < 4 workstreams | Lightweight (1–2 bullets per section) |
| 4–8 workstreams | Standard (3–5 bullets per section) |
| > 8 workstreams | Deep (full ThinkingPath: Retrospective Extraction) |

For deep retros, use the `retrospective_extraction_path()` from
`conductor/thinking_paths.py` to guide the deliberation.
