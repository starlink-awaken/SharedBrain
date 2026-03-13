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
task: Interpret SharedBrain architecture from first principles deeply systematically
slug: 20260303-202736_interpret-sharedbrain-architecture-first-principles
effort: extended
phase: complete
progress: 20/20
mode: interactive
started: 2026-03-03T20:27:36+0800
updated: 2026-03-03T20:36:24+0800
Authority: docs/AGENTS.md
---

## Context
You are analyzing SharedBrain B-OS and want a deep, systematic, first-principles interpretation of its architecture.
Focus areas: (1) core axioms and how SOUL.md goals translate into technical constraints and code, (2) fractal 7-chakra repetition across scales,
(3) EU metabolism as stability feedback, (4) CognitiveBus + persona system as decentralized decision engine, (5) Symphony protocol as a formal
alignment method.

Out of scope: proposing new features, changing code, or modifying protected governance/dna paths.

### Risks
- Some "axioms" are normative docs; runtime enforcement may be partial.
- Repo contains symlinked paths; reading the wrong mirror can mislead.
- The metaphor layer can obscure practical control loops if not grounded in code.

### Plan
1) Extract first-principles axioms from SOUL + DNA.
2) Map each axiom to enforcement surfaces in code/docs.
3) Explain fractal replication rules across layers and domains.
4) Analyze EU loop: taxation, downgrade, emergency loan, rewards.
5) Analyze CognitiveBus: modes, persona constraints, governance.
6) Formalize Symphony as alignment gates and artifact pipeline.
7) Synthesize anti-entropy rationale and escalation triggers.

## Criteria
- [x] ISC-1: Map SOUL.md axioms S0-S7 to concrete mechanisms.
- [x] ISC-2: Explain Prime Axiom authority and realized-substance constraint.
- [x] ISC-3: Identify enforcement points for immutability and write protection.
- [x] ISC-4: Ground truth-seeking in verification, audits, and invariants.
- [x] ISC-5: Ground entropy reduction in soft-coding, SSOT, and excretion.
- [x] ISC-6: Map 7-chakra layers to repo directories and responsibilities.
- [x] ISC-7: Explain D-Domain isomorphism and membrane schema recursion.
- [x] ISC-8: Explain holo-prefix naming as coordinate system across scales.
- [x] ISC-9: Describe EnergyLedger atomicity and persistence mechanisms.
- [x] ISC-10: Explain BaseMembrane metabolic tax and economy reporting path.
- [x] ISC-11: Explain downgrade threshold and emergency loan as feedback loop.
- [x] ISC-12: Explain cost-table override and default TAX_RATES behavior.
- [x] ISC-13: Explain EnergyDistributor budgeting strategies for intent DAGs.
- [x] ISC-14: Explain CognitiveBus dual modes and persona prompt-wrapping.
- [x] ISC-15: Explain BDSK persona matrix and Board review triggers.
- [x] ISC-16: Connect Symphony phase roles to worker archetypes and routing.
- [x] ISC-17: Deconstruct Symphony phases into artifacts and alignment gates.
- [x] ISC-18: Explain BOS-URI + Omni-Bus as enforced decoupling mechanism.
- [x] ISC-19: Synthesize how architecture mitigates AI agent entropy loops.
- [x] ISC-20: State escalation triggers warranting more complex architecture.

## Decisions

## Verification
- Axioms and philosophical constraints: `SOUL.md`, `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md`.
- Fractal microkernel/isomorphism and naming: `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md`.
- Unified routing and bus constraints: `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md`, `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md`.
- Membrane schema and enforcement surfaces: `nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md`, `nucleus/Z-Microkernel/organs/base_membrane.py`.
- Metabolic EU loop and atomic ledger: `organs/D-Economy/organs/energy_ledger.py`, `organs/D-Economy/README.md`.
- Sacred path protection and audit hooks: `organs/D-Immunity/organs/immunity_guard.py`.
- Persona matrix and S-CPU: `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md`, `nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-15_persona_matrix_axiom.md`, `organs/D-Execution/organs/engine/cognitive_bus.py`.
- Symphony protocol and role matrix: `organs/D-Execution/rules/symphony_protocol.md`, `docs/50-reference/deep-dive/31-symphony-protocol.md`, `organs/D-Execution/organs/agent_orchestrator.py`.
