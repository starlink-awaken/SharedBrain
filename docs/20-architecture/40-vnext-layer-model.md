---
Type: ArchitectureSpec
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-27'
Authority: ARCHITECTURE.md
Layer: L3
Summary: Recommended vNext layer model for SharedBrain, including Coordination Layer and Sovereign Lifeform Layer overlays.
Tags:
- architecture
- layering
- coordination
- hive
- sovereignty
- swarm
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainVNextLayerModel) :
    Define(Goal)    : 给出 SharedBrain 从 current 到 better 的正式分层表达与 contract map
    Define(Scope)   : 当前形态、推荐形态、远期理想态、两层 overlay、边界与映射
□ (Layer_Model_Useful ↔ Architecture_reviews_can_locate_coordination_and_lifeform_changes)
Constraint: "[!!] Preserve the physical dependency law while elevating semantic overlays"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当用户或 agent 需要判断某项能力属于哪个层、是否应该新增 root runtime 包、是否是 orchestration concern 还是 lifeform concern 时，优先使用本页。
>
> **使用时机**:
> 1. 评估架构方向、ADR 或 swarm 演进方案时
> 2. 需要把 `Z-* / D-* / bin` 与 Coordination / Lifeform overlay 联系起来时
>
> **禁止行为**:
> - 不要把本页误解为“必须马上重排所有目录”

# SharedBrain vNext Layer Model

## 1. Why this document exists

SharedBrain 当前的物理分层是稳定且必要的：

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

但系统语义已经不止于 “microkernel + organs”。
仓库中已经出现两类更高阶能力：

- **跨器官的 workflow / orchestration / conductor / control plane**
- **节点 / 蜂巢 / 附身 / 驾驶舱 / 谱系 / 装配 的数字生命模型**

本页将它们正式命名为：

- **Coordination Layer**
- **Sovereign Lifeform Layer**

## 2. Current vs Better vs Ideal

### 2.1 Current

```mermaid
flowchart TB
    U["User / External Clients"] --> BIN["bin / CLI / daemon / API"]
    BIN --> ORG["organs/D-*"]
    ORG --> MK["Z-Microkernel"]
    MK --> CORE["Z-Core"]
    CORE --> SPORE["Z-Spore"]
    ORG -.implicit.-> COORD["workflow / orchestration"]
    ORG -.implicit.-> LIFE["node / hive / possession / cockpit"]
```

### 2.2 Better (recommended)

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>bin / CLI / daemon / API / MCP / cockpit"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>HiveNode / NodeAssembly / lineage / possession / native / collective / cockpit"]

    COORD --> DOM["Capability Domains Layer
D-* organs"]
    LIFE --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core + SOUL"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore"]
```

### 2.3 Ideal (long-term v2)

```mermaid
flowchart TB
    U["Users / External / Cockpit"] --> SURF["surfaces/"]
    SURF --> LIFE["lifeforms/"]
    LIFE --> COORD["systems/coordination/"]
    COORD --> FED["systems/federation/"]
    COORD --> CAPS["capabilities/"]
    FED --> CAPS
    CAPS --> KERNEL["kernel/"]
    KERNEL --> CONST["constitution/"]
```

## 3. Recommended formal model

The recommended architecture is:

1. **Primal Substrate Layer** — `nucleus/Z-Spore`
2. **Constitution & Law Layer** — `SOUL.md`, `nucleus/Z-Core`
3. **Kernel Substrate Layer** — `nucleus/Z-Microkernel`
4. **Capability Domains Layer** — `organs/D-*`
5. **Coordination Layer** — workflow, orchestration, scheduler, control plane
6. **Sovereign Lifeform Layer** — node, hive, assembly, lineage, possession, cockpit
7. **External Surfaces Layer** — `bin/`, CLI, daemon, API, MCP

## 4. Layer definitions

### 4.1 Primal Substrate Layer
- Base membrane
- Base event
- primordial substrate
- genome-like foundational primitives

### 4.2 Constitution & Law Layer
- axioms
- intent
- law
- sovereignty rules
- protocol boundaries

### 4.3 Kernel Substrate Layer
- routing
- session
- EventBus
- syscall
- rpc
- transport
- daemon substrate

### 4.4 Capability Domains Layer
- D-Execution
- D-Memory
- D-Gateway
- D-Governance
- D-Genesis
- D-Immunity
- D-Monitoring
- D-Economy
- D-Logos
- D-Harvest
- D-KnowledgeIntegration
- D-Excretion

### 4.5 Coordination Layer
Cross-domain layer for:
- workflow
- conductor
- orchestration
- scheduler
- phase / cycle
- delegation
- control plane

### 4.6 Sovereign Lifeform Layer
Cross-domain layer for:
- HiveNode
- NodeAssembly
- lineage
- sovereignty
- possession
- cockpit
- native / collective runtime modes
- template / queen / hive spawning

### 4.7 External Surfaces Layer
- CLI
- daemon commands
- API
- MCP
- cockpit ingress

## 5. Coordination Layer contract map

### Canonical contracts
- `nucleus/interfaces/collective_orchestration.py`
- `nucleus/interfaces/worker_context.py`
- `nucleus/interfaces/external_onboarding.py`

### Governance / workflow SSOT
- `organs/D-Governance/organs/workflow_engine.py`
- `organs/D-Governance/organs/phase_manager.py`
- `organs/D-Governance/organs/cycle_runner.py`
- `organs/D-Governance/organs/collab_protocol.py`
- `organs/D-Governance/organs/committee.py`

### Runtime realizers
- `organs/D-Execution/organs/agent_orchestrator.py`
- `organs/D-Execution/organs/semantic_orchestrator.py`
- `organs/D-Execution/organs/workflow_engine_v4.py`
- `organs/D-Execution/organs/swarm_lifecycle_manager.py`
- `organs/D-Execution/organs/transfer_orchestrator.py`
- `organs/D-Execution/organs/engine/a2a_protocol.py`

### Kernel substrate
- `nucleus/Z-Microkernel/organs/event_bus.py`
- `nucleus/Z-Microkernel/organs/domain/domain_bus.py`
- `nucleus/Z-Microkernel/infrastructure/session/session_manager.py`
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py`
- `nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py`

### External surfaces
- `bin/bos_cli/workflow_cmd.py`
- `bin/bos_cli/conductor_cmd.py`
- `bin/bos_cli/task_cmd.py`
- `bin/bos_cli/daemon_cmd.py`

## 6. Sovereign Lifeform Layer contract map

### Canonical truth objects
- `nucleus/interfaces/hive_node.py`
- `nucleus/interfaces/node_assembly.py`
- `nucleus/interfaces/node_identity.py`
- `nucleus/interfaces/node_registration_view.py`

### Sovereignty / lifecycle / mode contracts
- `nucleus/interfaces/possession.py`
- `nucleus/interfaces/possession_binding.py`
- `nucleus/interfaces/cockpit_mode.py`
- `nucleus/interfaces/lineage_governance.py`
- `nucleus/interfaces/template_contracts.py`
- `nucleus/interfaces/memory_mount.py`

### Runtime carrier seam
- `nucleus/interfaces/worker_context.py`
- `nucleus/interfaces/external_onboarding.py`

### Lifeform realizers
- `organs/D-Genesis/organs/queen_system.py`
- `organs/D-Genesis/organs/organ_incubator.py`
- `organs/D-Genesis/organs/autonomous_evolver.py`
- `organs/D-Gateway/organs/possession_manager.py`
- `organs/D-Execution/organs/engine/possession_multi_session.py`

### Continuity / memory realizers
- `organs/D-Memory/organs/role_profile.py`
- `organs/D-Memory/organs/role_memory_manager.py`
- `organs/D-Memory/organs/unified_memory_api.py`

## 7. Shared seam rules

The following concepts must not splinter into multiple incompatible truths:

- `worker_context`
- `node_identity`
- `collective_orchestration`
- `external_onboarding`
- `node_registration_view`

## 8. Preserved constraints

### 8.1 Physical runtime dependency law remains mandatory
`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

### 8.2 No new root runtime domain by default
Coordination and Sovereign Lifeform are **architectural overlays**, not immediate filesystem replatforming.

### 8.3 `bin/` stays a surface
External surfaces must not become the canonical truth for contracts or lifecycle semantics.

## 9. Why this model is the current recommendation

This model is recommended because it:

- preserves the current working runtime law
- makes the already-emergent higher-order semantics explicit
- creates a cleaner path toward multi-machine, multi-role, multi-level swarm operation
- avoids a high-risk physical replatform too early

## 10. See also

- [`../../ARCHITECTURE.md`](../../ARCHITECTURE.md)
- [`../90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md`](../90-internal/governance/adr/ADR-020-coordination-lifeform-layers.md)
- [`../90-internal/governance/reports/2026-03-27-vnext-architecture-program.md`](../90-internal/governance/reports/2026-03-27-vnext-architecture-program.md)
