---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
accounts: chart of accounts (ASSET/LIABILITY/EXPENSE/INCOME/EQUITY)
postings: individual debit/credit entries
transactions: high-level event grouping
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Cost Ledger Module — SharedBrain Infrastructure

**Enforced by**: @Worker-Kiro (协调)
**Maintained by**: @Worker-VSCode

---

## Overview

The M8 Cost Ledger module provides foundational infrastructure for tracking and analyzing cost across SharedBrain. It focuses on **metering (token + resource usage)** and a **double-entry ledger schema** aligned with Rule-R (资源守恒) and the architecture report.

This is a **Week 1 foundation**: directory structure, metering prototype, and ledger schema. Budget enforcement and energy footprint tracking are scoped for later phases.

---

## Scope (Phase 1 Week 1)

- ✅ Directory structure and module README
- ✅ Metering middleware prototype (tiktoken + psutil)
- ✅ Double-entry ledger schema (SQLite)
- ⏳ Budget enforcement (Phase 2)
- ⏳ Carbon footprint tracking (Phase 2/3)

---

## Directory Layout

```
Infrastructure/Cost/
├── README.md
├── metering.py
├── ledger_schema.sql
├── __init__.py
├── .gitkeep
└── tests/
    └── test_metering.py
```

---

## Metering Middleware

### What it measures

- **Token usage**: counts input tokens via `tiktoken`
- **Resource usage**: captures CPU percentage and memory footprint via `psutil`

### Output types

- `TokenMeasurement`: model + token count
- `ResourceMeasurement`: cpu_percent + rss_bytes + vms_bytes
- `MeteringSnapshot`: timestamp + token + resource + duration_ms

### Notes

- Dependencies are **lazy-loaded** (imported only when needed)
- If dependencies are missing, a clear `RuntimeError` guides installation

---

## Ledger Data Model (SQLite)

The ledger schema uses a **double-entry** model, inspired by Beancount:

### Core Tables

- **accounts**: chart of accounts (ASSET/LIABILITY/EXPENSE/INCOME/EQUITY)
- **transactions**: high-level event grouping
- **postings**: individual debit/credit entries

### Double-Entry Rules

- Every transaction must satisfy: **sum(debits) = sum(credits)**
- Costs are recorded as **debits**; value/offsets are **credits**
- Currency defaults to `USD` for baseline accounting (token costs can be normalized)

### Suggested Account Types

- `EXPENSE:LLM:Tokens`
- `EXPENSE:Infra:CPU`
- `EXPENSE:Infra:Memory`
- `INCOME:Value:TimeSaved`
- `INCOME:Value:QualityGain`

---

## Usage (Example)

```python
from Infrastructure.Cost.metering import measure_text

snapshot = measure_text("hello world")
print(snapshot.tokens.tokens, snapshot.resources.rss_bytes)
```

---

## Testing

Run module tests:

```bash
python3 -m pytest Infrastructure/Cost/tests/
```

> Tests auto-skip if `tiktoken` or `psutil` is not available.

---

## References

- Architecture Report: `Report/20260213_Architecture_Decomposition_SharedBrain_Nervous_System.md` (§3.2 M8)
- Task Assignment: `Report/20260213_Phase1_Week1_Task_Assignment.md`
- Rule-R: `L0/META_RULES.md`

---

**Maintainer Note**: This module is a foundation layer; do not overfit to a single billing model. Keep interfaces generic for future phases.
