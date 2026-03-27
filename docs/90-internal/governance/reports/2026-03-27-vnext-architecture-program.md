---
Type: Program
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: docs/90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md
Layer: L4
Domain: governance
Module: reports
Summary: vNext architecture program for SharedBrain covering manifesto, principles, roadmap, review checklist, and document index.
Keywords:
- governance
- architecture
- roadmap
- checklist
- manifesto
- swarm
---

## 0. 形式化摘要 ≝

```logic
Program(VNextArchitectureProgram) :
    Define(Goal)    : 把 SharedBrain 从 current 架构表达推进到 better 架构表达
    Define(Scope)   : manifesto、principles、roadmap、checklist、materials index
□ (Program_Operational ↔ Teams_can_use_it_to_drive_documentation_and_runtime_convergence)
Constraint: "[!!] The program must preserve current runtime law while improving semantic clarity"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要把 vNext 架构从“理念”推进成“文档、治理与路线图”时，使用本页作为 program-level 总入口。
>
> **使用时机**:
> 1. 规划 Current → Better 的文档/治理迭代时
> 2. 评审 swarm / hive / orchestration 相关后续工作时
>
> **禁止行为**:
> - 不要把本页视为已完成状态报告；它是 program guide，不是 burn-down snapshot

# SharedBrain vNext Architecture Program

## 1. Manifesto

SharedBrain 不再应只被理解为一个 **microkernel + organs** 的系统。
它的下一阶段目标，是演化为一个 **constitutional swarm operating system**：

- 以 `SOUL.md` 与 `Z-Core` 作为宪法与法律来源
- 以 `Z-Microkernel` 作为统一 runtime substrate
- 以 `D-*` 作为领域能力器官
- 以 **Coordination Layer** 组织多器官协同
- 以 **Sovereign Lifeform Layer** 实现节点、蜂巢、附身、驾驶舱与数字生命
- 以 `bin/` / daemon / API / MCP 作为唯一对外表面

SharedBrain vNext 的目标，不是成为更复杂的工具集合，而是成为一个 **可治理、可演化、可联邦、可涌现数字生命的操作系统**。

## 2. vNext Architecture Principles

1. **Constitution First** — 先服从 `SOUL.md + Z-Core`，再谈 capability
2. **Kernel Stays Thin** — `Z-Microkernel` 只做 substrate，不吞业务
3. **Domains Provide Capabilities, Not Global Order** — `D-*` 提供能力，不直接定义全局秩序
4. **Coordination Is a First-Class Layer** — workflow / conductor / orchestration / control plane 必须是正式层
5. **Lifeform Is a First-Class Layer** — HiveNode / NodeAssembly / lineage / cockpit / possession 必须是正式层
6. **Contracts Before Implementations** — 先 canonical contract，再扩实现
7. **Single Source of Truth per Concept** — node / assembly / lineage / possession 不允许多真相对象并存
8. **Control Plane Central, Execution Distributed** — 控制面统一，执行面可分布
9. **Local Mode Is a Degenerate Case of Swarm Mode** — 单机模式应是蜂群模式的最小特例
10. **Governance and Observability Are Built-In** — 授权、审计、观测、恢复不是后补项

## 3. Current → Better Migration Roadmap

### Phase 0 — 命名统一
- 更新 README / ARCHITECTURE / ADR
- 正式采用 Coordination Layer 与 Sovereign Lifeform Layer
- 统一术语：role / worker / node / hive / possession / cockpit / lineage

### Phase 1 — Contract 收敛
- 收敛 Coordination Layer canonical contracts
- 收敛 Sovereign Lifeform Layer canonical truth objects
- 明确 run_mode、control_plane、lineage、assembly 语义

### Phase 2 — Ownership 收敛
- `D-Governance`: policy / workflow governance
- `D-Execution`: runtime orchestration / dispatch
- `D-Genesis`: assembly / spawn / evolution
- `D-Memory`: continuity / mounts / inheritance surfaces
- `D-Gateway`: possession ingress / external handoff
- `Z-Microkernel`: routing / session / transport substrate

### Phase 3 — Runtime 收敛
- 减少 orchestrator 语义分裂
- 让 HiveNode / NodeAssembly / possession / cockpit 真正贯通 runtime path
- 让 coordination contracts 从文档进入实际 runtime behavior

### Phase 4 — Distributed Foundations
- distributed session / possession store
- storage abstraction
- distributed lock / lease
- unified cluster control plane
- remote worker dispatch
- node registry + topology observability

### Phase 5 — 架构固化
- architecture review gate
- swarm / hive integration tests
- anti-drift lint / contract checks
- observability baseline for topology / control / lineage

## 4. Architecture Review Checklist

### 4.1 Change classification
- 标明影响层：Surface / Coordination / Lifeform / Domain / Kernel / Constitution
- 标明类型：capability / orchestration / lifeform / federation / governance
- 标明 canonical contract touched

### 4.2 Boundary review
- 保持物理依赖律：`organs/D-* → Z-Microkernel → Z-Core → Z-Spore`
- 不新增未经批准的新 root runtime domain
- 不引入 parallel runtime truth
- 外部入口保持在 `bin/` / API / daemon / MCP surfaces

### 4.3 Coordination review
- orchestration goal 是否明确
- workflow / phase / cycle 是否有清晰 owner
- control-plane metadata 是否一致传播
- 是否重复发明新的 orchestrator semantics

### 4.4 Lifeform review
- 是否修改了 node / assembly / lineage / possession / cockpit / run_mode
- 是否引入第二套 node/hive truth
- 是否保持 identity continuity / governance scope / ownership clear

### 4.5 Distributed readiness review
- 改动是 single-process、single-node、federation-aware 还是 cluster-ready
- 没有把 process-local env/state 当成 cluster-global truth
- state ownership 是否明确：local / node / cluster
- 是否考虑 locking / leasing / split-brain / idempotency / recovery

### 4.6 Governance / security / observability review
- governance scope explicit
- risk tier explicit
- auditability explicit
- 能回答：谁控制、谁被控制、在哪个 node/session/role 上发生、是否跨机

### 4.7 Required output
每次 review 都应输出：
- layer impacted
- canonical contract touched
- governance impact
- distributed impact
- observability impact
- compatibility impact
- final decision

## 5. Materials index

### Public / architecture-facing
- `README.md`
- `ARCHITECTURE.md`
- `docs/20-architecture/40-vnext-layer-model.md`
- `docs/50-reference/53-architecture-simplified.md`

### Governance / internal
- `docs/90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md`
- `docs/90-internal/governance/reports/2026-03-27-vnext-architecture-program.md`

## 6. Success criteria

This program is considered effective when:

- the repo can clearly answer where coordination lives
- the repo can clearly answer where sovereign lifeform semantics live
- future swarm-mode changes can be reviewed against explicit layers and contracts
- docs and code stop diverging on the meaning of workflow, node, hive, possession, cockpit, and lineage
