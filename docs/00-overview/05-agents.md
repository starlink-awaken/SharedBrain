---
Type: Unknown
Status: ACTIVE
Version: 1.0.0
Owner: '@Unassigned'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# AGENTS.md — SharedBrain B-OS Agent Architecture

> Authoritative reference for AI coding agents, contributors, and automated tooling
> operating on this codebase.
## 2. Code Conventions

- **Python ≥ 3.10** — use native `X | Y` unions, `match`, PEP 604.
- **Ruff** for lint + format (`pyproject.toml` config).
  Run: `python3 -m ruff check . --fix --unsafe-fixes`
- **Pytest** for all tests.
  Run: `python3 -m pytest tests/ -q --timeout=60`
- All public modules carry a YAML frontmatter docstring (Type/Status/Layer/Summary).
- `_log = logging.getLogger(__name__)` — standard logger name.
## 4. Running the Test Suite

```bash
# Integration tests (must show 18 passed)
python3 -m pytest tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py -q --timeout=30

# Broader unit tests
python3 -m pytest tests/unit/nucleus/ tests/unit/organs/ -q --timeout=60 \
  --continue-on-collection-errors \
  --ignore=tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py \
  --ignore=tests/unit/organs/D-Memory/nks
```

---

## 5. Making Changes

1. Interfaces in `nucleus/interfaces/` are **frozen contracts** — do not
   remove or rename public symbols without a migration.
2. Every new `ISynapseWorker` implementation must pass the three-method
   contract (`describe`, `accept`, `heartbeat`).
3. Run `python3 -m ruff check . --fix` before committing.
4. Commit message format: `type(scope): summary\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`
