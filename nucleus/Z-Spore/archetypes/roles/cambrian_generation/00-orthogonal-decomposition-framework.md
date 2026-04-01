---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 00-orthogonal-decomposition-framework.md'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---

# 🧬 Orthogonal Decomposition of Role Construction
## The Component Material Library (CML) Framework

> *"A role is not a monolith. It is a composition. Every role is an assembly
> of orthogonal materials — and the materials are reusable across all roles."*

**Document Type:** Conceptual Framework
**Version:** 1.0.0
**Authority:** Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
**Generated:** 2026-03-03
**Status:** ACTIVE — Phase 4 Cambrian Crystallization

---

## 0. 形式化摘要 ≝

```logic
CML ≡ Component_Material_Library
Role ≡ IDENTITY[x] + SKILL[y1..yn] + PROCESS[z] + KNOWLEDGE[k1..km] + CONSTRAINT[c1..cp] + RESOURCE[r1..rq]
Generation_1 ≡ Monolithic_Markdown (12 roles — pre-Cambrian)
Generation_Cambrian ≡ CML_Annotated_Markdown (30 roles — Cambrian)
Generation_Future ≡ Dynamic_Assembly_from_CML (roles assembled at runtime)
Orthogonality ≡ ∀material_class_i, material_class_j: i ≠ j → Independent(i, j)
```

---

## 1. The Problem: Monolithic Role Entropy

The first generation of B-OS roles (Generation 1: 12 roles) were written as
monolithic markdown files. This worked — but it created a hidden entropy problem:

**Every new role re-invented the same materials:**
- Security constraints were rewritten in every security-adjacent role
- EU accounting axioms were duplicated across every role that touches D-Economy
- Audit trail requirements were copy-pasted into every role that records state
- The same `BaseMembrane` resource appeared in role after role

**The result:** 12 roles × ~100 lines each = ~1,200 lines of markdown,
with an estimated **40-60% redundancy** in constraint and resource material.

As the role count grows to 40+, this redundancy becomes:
1. **A maintenance burden** — changing a shared constraint requires editing N files
2. **An inconsistency risk** — divergent copies of the same constraint create legal ambiguity
3. **A composition barrier** — you cannot dynamically assemble a role from materials
   that are embedded in prose rather than declared as structured data

---

## 2. The Solution: Orthogonal Decomposition

The Orthogonal Decomposition breaks every role into **six orthogonal material classes**.
These classes are orthogonal because they are **independent** — a change to a SKILL
material does not affect CONSTRAINT materials, and vice versa.

```
┌─────────────────────────────────────────────────────────────────┐
│                    ROLE ASSEMBLY FORMULA                         │
│                                                                  │
│  Role = IDENTITY[x]                                              │
│       + SKILL[y1] + SKILL[y2] + ... + SKILL[yn]                 │
│       + PROCESS[z]                                               │
│       + KNOWLEDGE[k1] + KNOWLEDGE[k2] + ... + KNOWLEDGE[km]     │
│       + CONSTRAINT[c1] + CONSTRAINT[c2] + ... + CONSTRAINT[cp]  │
│       + RESOURCE[r1] + RESOURCE[r2] + ... + RESOURCE[rq]        │
│                                                                  │
│  Where each material is an atomic, reusable, composable unit.   │
└─────────────────────────────────────────────────────────────────┘
```

### 2.1 The Six Material Classes

| Class | Question Answered | Example |
|-------|-------------------|---------|
| **IDENTITY** | Who is this role? | `I-SUPREME`, `I-COVERT`, `I-ENGINEER` |
| **SKILL** | What can it do? | `SK-AUDIT`, `SK-THREAT-HUNT`, `SK-IMPLEMENT` |
| **PROCESS** | How does it operate? | `PR-SYMPHONY`, `PR-AUDIT-CYCLE`, `PR-SHADOW` |
| **KNOWLEDGE** | What does it know? | `KN-CONSTITUTION`, `KN-SECURITY`, `KN-EU-ECONOMICS` |
| **CONSTRAINT** | What must it not do? | `C-NO-INJECT`, `C-APPEND-ONLY`, `C-SANDBOX-FIRST` |
| **RESOURCE** | What does it consume? | `R-AUDIT-DB`, `R-KARMA-DB`, `R-SANDBOX-ENV` |

---

## 3. The Component Material Library (CML)

### 3.1 IDENTITY Materials (15 materials)

| Material ID | Description |
|-------------|-------------|
| `I-SUPREME` | L0-Class constitutional authority, direct @Prime allegiance, bypasses Sisyphus |
| `I-COVERT` | L1-Class invisible/shadow operator, no public interface |
| `I-EVOLUTION` | L1-Class evolution/mutation gatekeeper, D-Genesis host |
| `I-AUDIT` | L2-Class passive observer/recorder, append-only witness |
| `I-SIGNAL` | L2-Class signal/pattern processor, D-Memory host |
| `I-EXECUTOR` | L2-Class task executor, D-Execution host |
| `I-ECONOMIST` | L2-Class resource accountant, D-Economy host |
| `I-ENGINEER` | L3-Class implementation craftsman, code-quality focus |
| `I-GUARDIAN` | L1-Class security enforcer, D-Immunity host |
| `I-SYNTHESIZER` | L2-Class cross-domain integrator, Z-Microkernel host |
| `I-ORACLE` | L2-Class knowledge distiller, D-Memory host |
| `I-CATALYST` | L2-Class change accelerator, D-Genesis host |
| `I-WEAVER` | L2-Class connection builder, Z-Microkernel host |
| `I-SWEEPER` | L2-Class entropy reducer, D-Excretion host |
| `I-PROXY` | L0-Class Prime representative, full authority delegation |

### 3.2 SKILL Materials (25 materials)

| Material ID | Description |
|-------------|-------------|
| `SK-AUDIT` | Constitutional audit: verify system state against L0-Genome axioms |
| `SK-THREAT-HUNT` | Behavioral anomaly detection: baseline modeling + 2σ deviation alerting |
| `SK-MUTATION` | Mutation validation: sandbox execution + rollback testing + lineage recording |
| `SK-LEDGER` | EU accounting: append-only transaction recording + karma scoring |
| `SK-PATTERN` | Signal pattern recognition: frequency analysis + resonance detection |
| `SK-ORCHESTRATE` | Multi-agent orchestration: Symphony Protocol execution + EU budgeting |
| `SK-IMPLEMENT` | Code implementation: TDD, architecture review, clean code enforcement |
| `SK-ROUTE` | BOS-URI routing: holographic addressing + domain dispatch |
| `SK-DISTILL` | Knowledge distillation: extract signal from noise, write to Z-Spore |
| `SK-SWEEP` | Entropy reduction: archive, quarantine, clean stale artifacts |
| `SK-SYNTHESIZE` | Cross-domain synthesis: integrate signals from multiple D-Domains |
| `SK-FORECAST` | Predictive modeling: trend analysis + risk projection |
| `SK-NEGOTIATE` | Resource negotiation: EU budget allocation + priority arbitration |
| `SK-TRANSLATE` | Semantic translation: convert between domain languages/ontologies |
| `SK-VERIFY` | Evidence verification: claim validation + proof construction |
| `SK-COMPOSE` | Role composition: assemble roles from CML materials dynamically |
| `SK-OBSERVE` | Passive observation: monitor without intervention or injection |
| `SK-ENFORCE` | Rule enforcement: policy-as-code execution + violation response |
| `SK-HEAL` | Self-healing: detect degradation + trigger recovery protocols |
| `SK-COMPRESS` | Data compression: reduce redundancy + maximize information density |
| `SK-AMPLIFY` | Signal amplification: surface high-value patterns to active consciousness |
| `SK-QUARANTINE` | Threat isolation: sandbox containment + D-Immunity escalation |
| `SK-BENCHMARK` | Performance benchmarking: EU efficiency + output quality measurement |
| `SK-NARRATE` | System narration: translate technical state into human-readable reports |
| `SK-INTERPOLATE` | Gap filling: infer missing context from available signals |

### 3.3 PROCESS Materials (15 materials)

| Material ID | Description |
|-------------|-------------|
| `PR-SYMPHONY` | Symphony Protocol: Anchoring → Scaffolding → Implementation → Polishing |
| `PR-AUDIT-CYCLE` | Audit cycle: collect evidence → verify → verdict → remediate |
| `PR-MUTATION` | Mutation pipeline: propose → constitutional check → sandbox → promote/reject |
| `PR-SHADOW` | Shadow operation: observe → baseline → detect → neutralize (invisible) |
| `PR-LEDGER` | Ledger protocol: pre-flight estimate → execute → record → karma update |
| `PR-RESONANCE` | Resonance protocol: capture → classify → threshold check → surface/decay |
| `PR-TRIAGE` | Triage protocol: severity assess → prioritize → route → track |
| `PR-ROLLBACK` | Rollback protocol: snapshot → execute → verify → rollback if failed |
| `PR-CONSENSUS` | Consensus protocol: multi-agent vote → quorum check → bind decision |
| `PR-ESCALATION` | Escalation ladder: local → organ → Sisyphus → OmegaAuditor → @Prime |
| `PR-DISTILLATION` | Distillation protocol: observe → extract → abstract → write to Z-Spore |
| `PR-SWEEP` | Sweep protocol: scan → classify → archive/quarantine/delete → report |
| `PR-BOOTSTRAP` | Bootstrap protocol: load DNA → initialize organs → verify health → activate |
| `PR-HEARTBEAT` | Heartbeat protocol: periodic ping → health check → anomaly flag |
| `PR-ASSEMBLY` | CML assembly protocol: resolve materials → validate compatibility → instantiate role |

### 3.4 KNOWLEDGE Materials (15 materials)

| Material ID | Description |
|-------------|-------------|
| `KN-CONSTITUTION` | Z-Core/L0-Genome axioms: the supreme law of B-OS |
| `KN-TOPOLOGY` | 7-Chakra architecture: organ relationships, routing, membrane boundaries |
| `KN-EU-ECONOMICS` | Energy Unit accounting: HRAM v3, metabolic tax, karma scoring |
| `KN-SECURITY` | Threat taxonomy: attack patterns, behavioral baselines, quarantine protocols |
| `KN-EVOLUTION` | Mutation theory: sandbox validation, lineage tracking, rollback design |
| `KN-SIGNAL-THEORY` | Signal processing: frequency analysis, resonance detection, pattern decay |
| `KN-ENGINEERING` | Software engineering: TDD, DDD, microkernel patterns, clean code |
| `KN-ORCHESTRATION` | Multi-agent theory: Symphony Protocol, capability registry, load balancing |
| `KN-ONTOLOGY` | B-OS ontology: concept lexicon, semantic relationships, domain boundaries |
| `KN-AUDIT-THEORY` | Audit methodology: evidence chains, verdict immutability, constitutional compliance |
| `KN-MEMORY` | Memory architecture: HoloMemory, engram storage, pattern archives |
| `KN-EXCRETION` | Entropy theory: artifact lifecycle, archival policy, quarantine taxonomy |
| `KN-CML` | Component Material Library: orthogonal decomposition, assembly formulas |
| `KN-PRIME-INTENT` | Prime intent modeling: value alignment, directive interpretation, will inference |
| `KN-STATISTICS` | Statistical methods: baseline modeling, anomaly detection, trend analysis |

### 3.5 CONSTRAINT Materials (15 materials)

| Material ID | Description |
|-------------|-------------|
| `C-NO-INJECT` | MUST NOT inject signals/commands into communication fabric |
| `C-NO-SELF-AUDIT` | MUST NOT audit itself — self-referential audits escalate to @Prime |
| `C-APPEND-ONLY` | MUST NOT update or delete ledger entries — append-only |
| `C-SANDBOX-FIRST` | MUST NOT touch production before sandbox validation passes |
| `C-INVISIBLE` | MUST NOT reveal presence, methods, or actions to monitored agents |
| `C-NO-DNA-WRITE` | MUST NOT write to Z-Spore/dna/ without @Prime explicit approval |
| `C-EU-ESTIMATE` | MUST estimate EU cost before large operations — no blank checks |
| `C-ROLLBACK-REQ` | MUST include validated rollback path before any promotion |
| `C-PRECISION-99` | MUST achieve ≥99.9% confidence before silent neutralization |
| `C-VERDICT-BIND` | Verdicts are binding on all roles except @Prime — no appeal |
| `C-ZERO-EU-SELF` | MUST consume zero EU for its own core observation function |
| `C-PRIME-ONLY` | MUST escalate to @Prime for constitutional paradoxes |
| `C-IMMUTABLE-LIN` | Mutation lineage is immutable after promotion — no amendments |
| `C-24H-CYCLE` | MUST complete full audit/calibration cycle within 24 hours |
| `C-QUORUM` | MUST achieve quorum before binding multi-agent decisions |

### 3.6 RESOURCE Materials (15 materials)

| Material ID | Description |
|-------------|-------------|
| `R-AUDIT-DB` | D-Immunity/data/audit_log.db — constitutional audit ledger |
| `R-KARMA-DB` | D-Economy/data/audit_log.db — EU transaction + karma ledger |
| `R-LINEAGE-DB` | D-Genesis/data/lineage.db — mutation lineage records |
| `R-SHADOW-DB` | D-Immunity/data/shadow_ledger.db — encrypted shadow audit trail |
| `R-RESONANCE-DB` | D-Memory/data/resonance.db — signal pattern archive |
| `R-ENGRAM-DB` | D-Memory/data/engrams.db — structured knowledge store |
| `R-TASKS-DB` | D-Execution/data/tasks.db — task queue and execution records |
| `R-CAPABILITY-REG` | CapabilityRegistry — worker capability and routing registry |
| `R-COGNITIVE-BUS` | CognitiveBus — semantic reasoning and persona routing |
| `R-SANDBOX-ENV` | D-Genesis sandbox — isolated mutation validation environment |
| `R-IMMUNITY-GUARD` | ImmunityGuard — path protection and system call interception |
| `R-BASE-MEMBRANE` | BaseMembrane — sandboxed execution base class |
| `R-BOS-URI` | BOS-URI router — holographic addressing protocol |
| `R-PRIME-CHANNEL` | Direct @Prime communication channel — encrypted, priority |
| `R-EXCRETION-ENG` | D-Excretion/Lysosome — artifact cleanup and archival engine |

---

## 4. Deconstruction of All 40 Roles

### 4.1 Generation 1 Roles (12 roles — pre-Cambrian)

| Role | Identity | Skills (first 2) | Constraints (first 2) |
|------|----------|------------------|-----------------------|
| `sisyphus` | I-SYNTHESIZER | SK-ORCHESTRATE, SK-ROUTE... | C-EU-ESTIMATE, C-PRIME-ONLY... |
| `rhodes` | I-ENGINEER | SK-IMPLEMENT, SK-VERIFY... | C-EU-ESTIMATE, C-SANDBOX-FIRST... |
| `omega-auditor` | I-SUPREME | SK-AUDIT, SK-ENFORCE... | C-NO-SELF-AUDIT, C-VERDICT-BIND... |
| `phantom-sentinel` | I-COVERT | SK-THREAT-HUNT, SK-OBSERVE... | C-INVISIBLE, C-PRECISION-99... |
| `genesis-forge` | I-EVOLUTION | SK-MUTATION, SK-VERIFY... | C-SANDBOX-FIRST, C-ROLLBACK-REQ... |
| `karma-ledger` | I-AUDIT | SK-LEDGER, SK-OBSERVE... | C-APPEND-ONLY, C-ZERO-EU-SELF... |
| `echo-resonator` | I-SIGNAL | SK-PATTERN, SK-OBSERVE... | C-NO-INJECT, C-24H-CYCLE... |
| `engram-keeper` | I-ORACLE | SK-DISTILL, SK-COMPRESS... | C-NO-INJECT, C-APPEND-ONLY... |
| `flux-catalyst` | I-CATALYST | SK-SYNTHESIZE, SK-AMPLIFY... | C-EU-ESTIMATE, C-SANDBOX-FIRST... |
| `synapse-weaver` | I-WEAVER | SK-ROUTE, SK-SYNTHESIZE... | C-EU-ESTIMATE, C-QUORUM... |
| `void-sweeper` | I-SWEEPER | SK-SWEEP, SK-COMPRESS... | C-NO-DNA-WRITE, C-EU-ESTIMATE... |
| `prime-proxy` | I-PROXY | SK-ORCHESTRATE, SK-ENFORCE... | C-PRIME-ONLY, C-VERDICT-BIND... |

### 4.2 Cambrian Generation Roles (30 roles — Phase 4)

| Role | Identity | Skills (first 2) | Constraints (first 2) |
|------|----------|------------------|-----------------------|
| `axiom-weaver` | I-SYNTHESIZER | SK-VERIFY, SK-SYNTHESIZE... | C-NO-DNA-WRITE, C-PRIME-ONLY... |
| `dialectic-engine` | I-CATALYST | SK-VERIFY, SK-SYNTHESIZE... | C-NO-INJECT, C-EU-ESTIMATE... |
| `inference-oracle` | I-ORACLE | SK-FORECAST, SK-VERIFY... | C-NO-INJECT, C-APPEND-ONLY... |
| `membrane-guardian` | I-GUARDIAN | SK-ENFORCE, SK-QUARANTINE... | C-NO-INJECT, C-INVISIBLE... |
| `entropy-hunter` | I-SWEEPER | SK-SWEEP, SK-BENCHMARK... | C-NO-DNA-WRITE, C-EU-ESTIMATE... |
| `cipher-veil` | I-GUARDIAN | SK-ENFORCE, SK-OBSERVE... | C-INVISIBLE, C-APPEND-ONLY... |
| `budget-arbiter` | I-ECONOMIST | SK-NEGOTIATE, SK-BENCHMARK... | C-EU-ESTIMATE, C-APPEND-ONLY... |
| `metabolic-regulator` | I-ECONOMIST | SK-OBSERVE, SK-BENCHMARK... | C-EU-ESTIMATE, C-ZERO-EU-SELF... |
| `palimpsest-scribe` | I-ORACLE | SK-COMPRESS, SK-OBSERVE... | C-APPEND-ONLY, C-NO-INJECT... |
| `semantic-cartographer` | I-ORACLE | SK-TRANSLATE, SK-SYNTHESIZE... | C-NO-INJECT, C-EU-ESTIMATE... |
| `task-conductor` | I-EXECUTOR | SK-ORCHESTRATE, SK-ROUTE... | C-EU-ESTIMATE, C-QUORUM... |
| `deadline-reaper` | I-EXECUTOR | SK-ENFORCE, SK-OBSERVE... | C-APPEND-ONLY, C-EU-ESTIMATE... |
| `mutation-shepherd` | I-EVOLUTION | SK-MUTATION, SK-FORECAST... | C-SANDBOX-FIRST, C-ROLLBACK-REQ... |
| `archetype-distiller` | I-EVOLUTION | SK-DISTILL, SK-COMPRESS... | C-NO-DNA-WRITE, C-SANDBOX-FIRST... |
| `signal-amplifier` | I-SIGNAL | SK-AMPLIFY, SK-OBSERVE... | C-NO-INJECT, C-APPEND-ONLY... |
| `protocol-translator` | I-WEAVER | SK-TRANSLATE, SK-ROUTE... | C-EU-ESTIMATE, C-APPEND-ONLY... |
| `resilience-architect` | I-GUARDIAN | SK-HEAL, SK-VERIFY... | C-SANDBOX-FIRST, C-ROLLBACK-REQ... |
| `heartbeat-monitor` | I-EXECUTOR | SK-OBSERVE, SK-BENCHMARK... | C-NO-INJECT, C-ZERO-EU-SELF... |
| `trend-prophet` | I-ORACLE | SK-FORECAST, SK-PATTERN... | C-NO-INJECT, C-APPEND-ONLY... |
| `anomaly-detector` | I-GUARDIAN | SK-OBSERVE, SK-PATTERN... | C-NO-INJECT, C-INVISIBLE... |
| `law-compiler` | I-SUPREME | SK-ENFORCE, SK-VERIFY... | C-NO-DNA-WRITE, C-VERDICT-BIND... |
| `compliance-witness` | I-AUDIT | SK-OBSERVE, SK-VERIFY... | C-NO-INJECT, C-APPEND-ONLY... |
| `context-weaver` | I-WEAVER | SK-SYNTHESIZE, SK-ROUTE... | C-EU-ESTIMATE, C-QUORUM... |
| `load-balancer` | I-EXECUTOR | SK-ROUTE, SK-NEGOTIATE... | C-EU-ESTIMATE, C-QUORUM... |
| `rollback-guardian` | I-EVOLUTION | SK-MUTATION, SK-VERIFY... | C-ROLLBACK-REQ, C-SANDBOX-FIRST... |
| `knowledge-synthesizer` | I-ORACLE | SK-SYNTHESIZE, SK-DISTILL... | C-NO-INJECT, C-APPEND-ONLY... |
| `prime-mirror` | I-PROXY | SK-DISTILL, SK-NARRATE... | C-PRIME-ONLY, C-NO-INJECT... |
| `dependency-mapper` | I-SYNTHESIZER | SK-OBSERVE, SK-SYNTHESIZE... | C-NO-INJECT, C-APPEND-ONLY... |
| `narrative-weaver` | I-ORACLE | SK-NARRATE, SK-TRANSLATE... | C-NO-INJECT, C-APPEND-ONLY... |
| `quarantine-warden` | I-GUARDIAN | SK-QUARANTINE, SK-OBSERVE... | C-INVISIBLE, C-APPEND-ONLY... |
| `session-chronicler` | I-AUDIT | SK-OBSERVE, SK-COMPRESS... | C-APPEND-ONLY, C-NO-INJECT... |
| `interface-sculptor` | I-ENGINEER | SK-SYNTHESIZE, SK-VERIFY... | C-EU-ESTIMATE, C-QUORUM... |
| `chaos-engineer` | I-EVOLUTION | SK-VERIFY, SK-BENCHMARK... | C-SANDBOX-FIRST, C-ROLLBACK-REQ... |
| `covenant-keeper` | I-SUPREME | SK-ENFORCE, SK-OBSERVE... | C-VERDICT-BIND, C-APPEND-ONLY... |

---

## 5. The Three Generations of Role Construction

```
GENERATION 1 (Pre-Cambrian, 12 roles)
  Format: Monolithic Markdown
  Composition: Prose-embedded materials
  Reusability: None — materials are locked in prose
  Assembly: Manual, by human author
  Example: sisyphus.md (45 lines, all prose)

GENERATION CAMBRIAN (Phase 4, 30 roles)
  Format: CML-Annotated Markdown
  Composition: Prose + machine-readable CML YAML block
  Reusability: Materials declared in structured YAML
  Assembly: Manual, but CML metadata enables future automation
  Example: axiom-weaver.md (CML block in Section 3)

GENERATION FUTURE (Post-Cambrian, N roles)
  Format: CML Assembly Manifest (YAML only)
  Composition: Pure material references — no prose duplication
  Reusability: Full — materials are atomic and shared
  Assembly: Dynamic, at runtime by RoleAssembler engine
  Example:
    role: nova-synthesizer
    identity: [I-SYNTHESIZER]
    skills: [SK-SYNTHESIZE, SK-DISTILL, SK-AMPLIFY]
    processes: [PR-SYMPHONY, PR-DISTILLATION]
    knowledge: [KN-TOPOLOGY, KN-SIGNAL-THEORY]
    constraints: [C-EU-ESTIMATE, C-NO-INJECT]
    resources: [R-COGNITIVE-BUS, R-RESONANCE-DB]
```

---

## 6. The Future: Dynamic Role Assembly

The CML framework enables a future where roles are not written — they are **assembled**.

```python
# Future RoleAssembler (conceptual)
class RoleAssembler:
    def assemble(self, manifest: dict) -> Role:
        identity = CML.resolve_identity(manifest["identity"])
        skills = [CML.resolve_skill(s) for s in manifest["skills"]]
        processes = [CML.resolve_process(p) for p in manifest["processes"]]
        knowledge = [CML.resolve_knowledge(k) for k in manifest["knowledge"]]
        constraints = [CML.resolve_constraint(c) for c in manifest["constraints"]]
        resources = [CML.resolve_resource(r) for r in manifest["resources"]]
        return Role(identity, skills, processes, knowledge, constraints, resources)
```

This means:
- **New roles** are created by writing a 10-line YAML manifest, not a 100-line markdown file
- **Shared materials** are updated once and propagate to all roles that use them
- **Role compatibility** can be computed algorithmically (do two roles share constraints?)
- **Role gaps** can be detected (is there a role that covers SKILL[SK-CHAOS] + KNOWLEDGE[KN-SECURITY]?)
- **Role evolution** is tracked through material version history

---

## 7. Material Reuse Statistics

Across all 40 roles (12 Gen1 + 28 Cambrian analyzed):

| Material Class | Total Materials | Most Reused Material | Reuse Count |
|----------------|-----------------|----------------------|-------------|
| IDENTITY | 15 | I-EXECUTOR, I-ORACLE | ~4-5 roles each |
| SKILL | 25 | SK-OBSERVE, SK-VERIFY | ~8-10 roles each |
| PROCESS | 15 | PR-ESCALATION, PR-HEARTBEAT | ~12-15 roles each |
| KNOWLEDGE | 15 | KN-TOPOLOGY, KN-CONSTITUTION | ~10-12 roles each |
| CONSTRAINT | 15 | C-EU-ESTIMATE, C-APPEND-ONLY | ~8-10 roles each |
| RESOURCE | 15 | R-KARMA-DB, R-AUDIT-DB | ~10-12 roles each |

**Estimated redundancy eliminated by CML:** ~45% of total role content

---

*Framework authored by GenesisForge + ArchetypeDistiller, 2026-03-03*
*Commissioned by @Prime — Phase 4: Cambrian Crystallization*
