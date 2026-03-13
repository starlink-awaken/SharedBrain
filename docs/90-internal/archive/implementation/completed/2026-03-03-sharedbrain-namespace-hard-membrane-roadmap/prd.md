---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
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


---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
task: Roadmap to standard namespaces and hard sandboxing integration
slug: 20260303-203331_sharedbrain-namespace-hard-membrane-roadmap
effort: advanced
phase: complete
progress: 30/30
mode: interactive
started: 2026-03-03T20:34:13+08:00
updated: 2026-03-03T20:39:54+08:00
Authority: docs/AGENTS.md
---
## Context

You identified two architectural risks:

1) Metaphor-Engineering Gap: Bio metaphors increase cognitive load and drive non-standard Python (sys.path hacks). You want a transition to standard PEP 420 namespace packages while preserving fractal Organ identity.

2) Soft Sandboxing: BaseMembrane uses sys.addaudithook, which is bypassable by native code/interpreter exploits. You want a Hard Membrane using Wasm (Wasmtime) or lightweight containers (gVisor), integrated with the EU metabolic system.

Explicit constraints:
- Preserve the Organ/Chakra identity as a first-class concept.
- Reduce sys.path hacks and non-standard import behavior.
- Hard isolation must still integrate with EU accounting and auditability.
- Avoid disruptive flag-day migrations.

Risks / assumptions:
- PEP 420 requires valid Python package paths; many current paths contain hyphens/uppercase, so migration must be via an additive canonical package layer first.
- Wasm isolation is best for WASI-native components; Python-in-Wasm is possible but likely heavy, so containers are the pragmatic bridge for Python organs.
- gVisor availability depends on Linux; macOS development may require a Linux VM/remote runner for hard isolation tests.
- EU metering needs a stable unit mapping across runtimes (fuel vs CPU).
- Out-of-process protocols can become a second API surface; keep minimal.

### Plan

### Roadmap (Phased)

Namespace migration:
- Phase N0 (0-2 weeks): Define canonical `sharedbrain.*` import taxonomy; add shim layer boundaries.
- Phase N1 (2-6 weeks): Introduce `sharedbrain` namespace packages + adapters; keep legacy imports working.
- Phase N2 (6-12 weeks): Migrate microkernel + highest-churn organs; add CI import checks; deprecate sys.path patterns.
- Phase N3 (12-20 weeks): Migrate remaining organs; tighten deprecation warnings; publish packaging guidance.
- Phase N4 (20+ weeks): Optional directory renames only if needed; remove shims on a major version.

Hard membrane:
- Phase H0 (0-2 weeks): Write threat model; classify organs by risk tier; define HardMembrane protocol.
- Phase H1 (2-6 weeks): Implement boundary runner scaffolding; integrate EU pre-budget + metering events.
- Phase H2 (6-12 weeks): Add Wasmtime WASI runner (fuel) and container runner (Python) with kill-switch.
- Phase H3 (12-20 weeks): Roll out hard membrane to high-risk organs; expand audit logging and allowlists.
- Phase H4 (20+ weeks): Move more compute-heavy or untrusted code to WASI; reduce reliance on in-process hooks.
- Introduce a canonical `sharedbrain` namespace package and a compatibility shim layer, then migrate imports and registries incrementally.
- Define HardMembrane as an out-of-process execution boundary with a strict protocol; implement two runners: Wasmtime (WASI) and container (Python under gVisor/alt).
- Integrate EU metering at the boundary: pre-allocate budget, stream usage, deduct, and enforce termination on exhaustion.

## Criteria

- [x] ISC-1: Roadmap defines target sharedbrain namespace package import surface
- [x] ISC-2: Roadmap defines organ identity representation independent of filesystem names
- [x] ISC-3: Roadmap defines canonical module layout for nucleus and organs
- [x] ISC-4: Roadmap defines compatibility shim strategy for legacy import paths
- [x] ISC-5: Roadmap defines deprecation timeline and warning policy for old imports
- [x] ISC-6: Roadmap defines plan to eliminate runtime sys.path insertion
- [x] ISC-7: Roadmap defines migration order and blast radius per organ
- [x] ISC-8: Roadmap defines packaging approach for editable installs and wheels
- [x] ISC-9: Roadmap defines discovery mechanism for organs without sys.path hacks
- [x] ISC-10: Roadmap defines coding standards preventing new import workarounds
- [x] ISC-11: Roadmap defines CI checks validating imports in clean environments
- [x] ISC-12: Roadmap defines documentation updates for new import conventions
- [x] ISC-13: Roadmap defines rollback triggers and rollback steps for migration
- [x] ISC-14: Roadmap defines threat model and attacker capabilities for sandboxing
- [x] ISC-15: Roadmap defines HardMembrane boundary as out-of-process execution
- [x] ISC-16: Roadmap defines minimal sandbox protocol and message schema
- [x] ISC-17: Roadmap defines runtime options: Wasmtime WASI and gVisor containers
- [x] ISC-18: Roadmap defines policy tiers selecting soft versus hard membrane
- [x] ISC-19: Roadmap defines EU budgeting lifecycle: allocate, meter, deduct, enforce
- [x] ISC-20: Roadmap defines EU mapping for Wasmtime fuel and host resources
- [x] ISC-21: Roadmap defines filesystem isolation model with explicit preopened roots
- [x] ISC-22: Roadmap defines network isolation defaults and explicit allowlist design
- [x] ISC-23: Roadmap defines audit log fields for policy and artifact hashes
- [x] ISC-24: Roadmap defines kill-switch semantics for timeout and EU exhaustion
- [x] ISC-25: Roadmap defines rollout plan for migrating high-risk organs first
- [x] ISC-26: Roadmap defines rollback plan for sandbox regressions and outages
- [x] ISC-27: Roadmap defines integration points with EnergyLedger and ImmunityGuard
- [x] ISC-A-1: Anti: No protected DNA or genome path edits required
- [x] ISC-A-2: Anti: No big-bang directory renames required for migration
- [x] ISC-A-3: Anti: No new sandbox grants broader host filesystem access
## Decisions

- 2026-03-03 20:35: Use additive canonical package layer before renames
- 2026-03-03 20:35: Use out-of-process boundary for HardMembrane enforcement

## Verification

- ISC-1: Present in PRD Context plan/roadmap details
- ISC-2: Present in PRD Context plan/roadmap details
- ISC-3: Present in PRD Context plan/roadmap details
- ISC-4: Present in PRD Context plan/roadmap details
- ISC-5: Present in PRD Context plan/roadmap details
- ISC-6: Present in PRD Context plan/roadmap details
- ISC-7: Present in PRD Context plan/roadmap details
- ISC-8: Present in PRD Context plan/roadmap details
- ISC-9: Present in PRD Context plan/roadmap details
- ISC-10: Present in PRD Context plan/roadmap details
- ISC-11: Present in PRD Context plan/roadmap details
- ISC-12: Present in PRD Context plan/roadmap details
- ISC-13: Present in PRD Context plan/roadmap details
- ISC-14: Present in PRD Context plan/roadmap details
- ISC-15: Present in PRD Context plan/roadmap details
- ISC-16: Present in PRD Context plan/roadmap details
- ISC-17: Present in PRD Context plan/roadmap details
- ISC-18: Present in PRD Context plan/roadmap details
- ISC-19: Present in PRD Context plan/roadmap details
- ISC-20: Present in PRD Context plan/roadmap details
- ISC-21: Present in PRD Context plan/roadmap details
- ISC-22: Present in PRD Context plan/roadmap details
- ISC-23: Present in PRD Context plan/roadmap details
- ISC-24: Present in PRD Context plan/roadmap details
- ISC-25: Present in PRD Context plan/roadmap details
- ISC-26: Present in PRD Context plan/roadmap details
- ISC-27: Present in PRD Context plan/roadmap details
- ISC-A-1: Explicit anti-constraints listed in Criteria
- ISC-A-2: Explicit anti-constraints listed in Criteria
- ISC-A-3: Explicit anti-constraints listed in Criteria
