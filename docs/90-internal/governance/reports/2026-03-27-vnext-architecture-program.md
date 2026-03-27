---
Type: Program
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md
Layer: L4
Domain: governance
Module: reports
Summary: vNext architecture program for SharedBrain, now explicitly named Project HIVE-CONTINUUM, covering manifesto, principles, roadmap, review checklist, and materials index.
Keywords:
- governance
- architecture
- roadmap
- checklist
- manifesto
- continuity
- federation
- multimodal
- swarm
---

## 0. 形式化摘要 ≝

```logic
Program(HIVE_CONTINUUM) :
    Define(Goal)    : 把 SharedBrain 从 overlay formalization 推进到 continuity / federation / multimodal surfaces 的可治理收敛
    Define(Scope)   : manifesto、principles、roadmap、checklist、materials index
□ (Program_Operational ↔ Teams_can_extend_wave2_semantics_without_replatforming_the_runtime_law)
Constraint: "[!!] The program must preserve the current runtime dependency law"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要把 vNext 架构从“已命名 overlay”推进到“已治理的 continuity / federation / multimodal seams”时，使用本页。
>
> **使用时机**:
> 1. 规划 Current → HIVE-CONTINUUM 的文档/治理迭代时
> 2. 评审 voice / dashboard / continuity / federation / legacy 相关后续工作时

# SharedBrain vNext Architecture Program — Project HIVE-CONTINUUM

## 1. Program name

第二阶段正式计划名：

**Project HIVE-CONTINUUM / 蜂巢连续体计划**

语义：

- `HIVE` — node / family hive / collective mind / federated emergence
- `CONTINUUM` — session continuity / identity continuity / memory continuity / legacy continuity

## 2. Manifesto

SharedBrain 不再应只被理解为一个 **microkernel + organs** 的系统。
第一阶段已经承认：

- Coordination Layer
- Sovereign Lifeform Layer

第二阶段必须继续承认：

- multimodal surfaces are architectural, not cosmetic
- continuity is architectural, not incidental persistence
- federation is architectural, not just “more governance features”
- legacy continuity is architectural, not just export tooling

因此，SharedBrain 的目标不是成为更复杂的工具集合，而是成为一个：

**constitutional swarm operating system with explicit multimodal ingress, continuity semantics, and federated lifeform governance**

## 3. HIVE-CONTINUUM principles

1. **Constitution First** — 先服从 `SOUL.md + Z-Core`，再谈 capability
2. **Kernel Stays Thin** — `Z-Microkernel` 只做 substrate，不吞业务
3. **Domains Provide Capabilities, Not Global Order** — `D-*` 提供能力，不直接定义全局秩序
4. **Coordination Is a First-Class Layer** — workflow / conductor / orchestration / control plane 必须是正式层
5. **Lifeform Is a First-Class Layer** — HiveNode / NodeAssembly / lineage / cockpit / possession 必须是正式层
6. **Surfaces Stay Thin, Multimodal Rich** — voice / dashboard / MCP 可以丰富，但不能变成真相源
7. **Continuity Is a First-Class Plane** — session / identity / context / migration / conflict convergence 必须被正式治理
8. **Federation Builds on Sovereignty** — family / collective semantics 必须建立在单节点主权之上
9. **Legacy Continuity Is Governed Memory** — 导出 / 转移 / 归档属于治理对象，不是无约束复制
10. **Contracts Before Implementations** — 先 canonical contract，再扩实现
11. **Single Source of Truth per Concept** — node / session / migration / hive membership / legacy export 不允许多真相对象并存
12. **Local Mode Is a Degenerate Case of Swarm Mode** — 单机模式应是蜂群模式的最小特例
13. **Governance and Observability Are Built-In** — 授权、审计、观测、恢复不是后补项

## 4. Roadmap

### Phase 0 — Overlay Formalization
- ADR-020
- vNext layer model
- base contract maps

### Phase 1 — Multimodal Surface Convergence
- align `D-Voice`
- align dashboard / cockpit surface semantics
- align MCP voice handlers as ingress only
- keep surface/state boundary explicit

### Phase 2 — Continuity Plane Convergence
- formalize session persistence
- formalize device sync / mobility
- formalize migration integrity
- formalize conflict convergence semantics

### Phase 3 — Federation & Collective Cognition
- formalize family hive membership and delegation
- formalize collective deliberation / federated cognition
- connect lifeform governance with assembly and runtime ownership

### Phase 4 — Legacy Continuity Governance
- formalize export / transfer / archive / restore semantics
- separate transferable continuity from non-transferable credentials
- align archival continuity with sovereignty / audit policy

### Phase 5 — Distributed Foundations
- distributed continuity substrate
- storage abstraction
- lease / lock / split-brain handling
- remote worker + remote cockpit surfaces

### Phase 6 — Architecture Hardening
- architecture review gate
- anti-drift contract checks
- swarm / continuity / federation integration tests
- observability baseline for continuity + control + lineage

## 5. Architecture review checklist

### 5.1 Change classification
- 标明影响层：Surface / Coordination / Lifeform / Domain / Kernel / Constitution
- 标明影响 seam：Multimodal / Continuity / Federation / Legacy
- 标明 canonical contract touched

### 5.2 Boundary review
- 保持物理依赖律：`organs/D-* → Z-Microkernel → Z-Core → Z-Spore`
- 不新增未经批准的新 root runtime domain
- 不把 dashboard / MCP / CLI payload 当成 truth object

### 5.3 Surface review
- 该变更是否只是 ingress / presentation？
- 是否把 surface 逻辑错误升级成 state ownership？
- 是否保持 `surface != truth`？

### 5.4 Continuity review
- 是否修改了 session / device / migration / conflict semantics？
- continuity artifact 是否有 checksum / signature / integrity semantics？
- state scope 是否明确：local / device / node / family / cluster？

### 5.5 Federation review
- 是否修改了 family hive / delegation / deliberation / federated inference？
- federation 是否建立在 sovereignty / consent / governance scope 之上？
- 是否清楚说明 owner domain？

### 5.6 Legacy review
- 是否修改 export / transfer / archive / restore 语义？
- 是否把 credential transfer 与 continuity transfer 混淆？
- auditability / reversibility 是否明确？

### 5.7 Required output
每次 review 都应输出：
- layer impacted
- seam impacted
- canonical contract touched
- governance impact
- distributed impact
- compatibility impact
- final decision

## 6. Materials index

### Public / architecture-facing
- `README.md`
- `ARCHITECTURE.md`
- `docs/20-architecture/40-vnext-layer-model.md`
- `docs/20-architecture/41-hive-continuum-contract-map.md`
- `docs/50-reference/53-architecture-simplified.md`

### Governance / internal
- `docs/90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md`
- `docs/90-internal/governance/adr/ADR-021-hive-continuum-extension.md`
- `docs/90-internal/governance/reports/2026-03-27-vnext-architecture-program.md`

## 7. Success criteria

This program is considered effective when:

- the repo can answer where multimodal surface semantics live
- the repo can answer where continuity semantics live
- the repo can answer where family / collective cognition semantics live
- the repo can answer where legacy continuity semantics live
- future changes stop mixing ingress, truth, governance, and continuity without naming the seam
