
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


# ADR-010 — Z-Spore Bootstrap `sys.path` Mutation Exception

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Layer** | nucleus/Z-Spore |
| **Scope** | `nucleus/Z-Spore/init/`, `nucleus/Z-Spore/engine/` |
| **Authority** | @Prime |
| **Supersedes** | — |
| **Related** | ADR-008 (layer-arrow enforcement), AGENTS.md P-2-02 |

---

## Context

P-2-02 in `AGENTS.md` forbids `sys.path.insert` throughout the codebase in favour of
proper package imports via underscore-alias (`organs.D_Execution.organs.*`).  However,
**three Z-Spore bootstrap files** contain `sys.path.insert` calls that pre-date this
convention and are architecturally motivated:

| File | Call site | Reason |
|------|-----------|--------|
| `nucleus/Z-Spore/init/base_membrane.py:57,59` | `sys.path.insert(0, _bos_root)` | Bootstraps the root package path before any other import can resolve |
| `nucleus/Z-Spore/engine/universal_worker.py:48,50` | `sys.path.insert(0, organs/)`, `Z-Microkernel/organs/` | Standalone worker process launched by subprocess; no PYTHONPATH set by launcher |
| `nucleus/Z-Spore/engine/agent_daemon_base.py:115` | `sys.path.insert(0, nucleus/interfaces)` | Long-lived daemon base initialised before full package context |

---

## Decision

`sys.path.insert` calls are **permitted exclusively** in Z-Spore bootstrap files when
all three of the following conditions are met:

1. **Bootstrap necessity** — the call occurs before standard package resolution is
   available (process startup or subprocess launch without inherited `PYTHONPATH`).
2. **Z-Spore layer** — the file lives in `nucleus/Z-Spore/init/` or
   `nucleus/Z-Spore/engine/` (the genome layer, permitted to bootstrap the runtime).
3. **Path is computed, not hardcoded** — the path is derived from `__file__`, `os.getcwd()`,
   or an environment variable; never a literal filesystem path.

Any `sys.path.insert` outside of these files is a violation of P-2-02 and must be
removed.

---

## Consequences

### Positive
- Bootstrap files continue to work in subprocess and fresh-process contexts.
- The rule is precise: exactly 5 call sites are approved; all others are violations.

### Negative
- `sys.path` mutation is order-sensitive and can mask import errors; new bootstrap
  additions require @Prime review.

---

## Enforcement

`tests/unit/nucleus/test_layer_enforcement.py` extends the static scanner to flag
`sys.path.insert` calls that appear **outside** the approved Z-Spore bootstrap files.

**Approved call-site fingerprints** (must not increase without ADR amendment):

```
nucleus/Z-Spore/init/base_membrane.py:57
nucleus/Z-Spore/init/base_membrane.py:59
nucleus/Z-Spore/engine/universal_worker.py:48
nucleus/Z-Spore/engine/universal_worker.py:50
nucleus/Z-Spore/engine/agent_daemon_base.py:115
```

---

## Alternatives Considered

1. **Remove all `sys.path.insert` + inject PYTHONPATH at launcher** — ideal long-term
   but requires updating every subprocess launch point (out of scope for current sprint).
2. **`importlib.util.spec_from_file_location`** — workable for single-module loads but
   not for bootstrapping an entire package tree.
3. **`pth` file in site-packages** — not portable to virtualenv deployments without
   additional setup.

The current approach is the lowest-risk path to compliance while keeping the system
operational.

---

*Approved: Wave 11 — ADR-010*
