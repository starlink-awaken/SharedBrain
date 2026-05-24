---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: "@Copilot"
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: SharedBrain product positioning, ecosystem role map, vision blueprint, and next-phase goals as the Workspace ecosystem control plane.
---

# SharedBrain Ecosystem Control Plane Design

## 🗺️ 位置与职责

本文件用于定义 SharedBrain 在 `~/Workspace` 生态中的产品定位、系统边界、能力版图、愿景蓝图与下一阶段目标。它回答的是“SharedBrain 在整个项目族里究竟扮演什么角色”，而不是某个单点功能如何实现。

## 📁 路由表

- 当前仓库产品入口：`README.md`
- 当前产品架构基线：`PRODUCT_ARCHITECTURE.md`
- 当前 active 实施项目：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`
- 本轮产品定位 spec：`docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`
- 后续 implementation plan：session `plan.md`（待 spec review 后生成）

## ✍️ 操作规范

- 优先定义 SharedBrain **做什么 / 不做什么**，避免 everything-app 漂移
- 优先定义 sibling projects 的角色边界，再定义 SharedBrain 的控制面位置
- 优先采用 service / registry / protocol / adapter integration，不默认采用 repo 合并
- 上层产品面必须服从 runtime truth，不得脱离 execution / governance / approval / observability 实际契约

## 🔗 依赖关系

- 依赖 `README.md` 与 `PRODUCT_ARCHITECTURE.md` 提供当前 SharedBrain 的产品基线
- 依赖 `~/Workspace` 中 DigitalBrainOS、KOS、Agora、gateway、agentmesh、MetaOS、eCOS、Forge、bos-skill-cli 的顶层定位文档
- 被后续 implementation planning、产品 roadmap、架构对齐与文档重构所使用

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md
```

## 📚 文档位置

- 产品总览：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- 架构深潜：`docs/20-architecture/`
- 当前 active 计划：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`

## 🔄 如何更新本文件

- 当主定位、主旗舰 surface、或 sibling project role map 发生变化时更新
- 当下一阶段目标从“ecosystem control plane”切换到新的 north star 时更新
- 修改后运行 `context_compiler --validate`

## 1. Problem statement

SharedBrain already has a strong runtime core, but its product identity inside the broader `~/Workspace` ecosystem is still ambiguous. At the same time, adjacent projects such as DigitalBrainOS, KOS, Agora, gateway, agentmesh, MetaOS, eCOS, Forge, and bos-skill-cli each hold meaningful pieces of the overall capability stack.

Without a clear role map, SharedBrain risks drifting into an “everything app” narrative, duplicating adjacent efforts, and weakening both product clarity and architecture integrity. This design defines SharedBrain as the **unified Agent OS control plane for the Workspace ecosystem**, establishes what it owns versus what it integrates, and sets the next-phase product goal around an operator-facing runtime console.

## 2. Design decision

### 2.1 Chosen positioning

SharedBrain should use a **dual-layer framing with a clear primary emphasis**:

- **Primary identity**: Workspace ecosystem control plane
- **Secondary product face**: Agent OS Runtime Console

This means SharedBrain is not positioned as the singular replacement for every adjacent project. Instead, it is the runtime kernel and operator control surface that turns the broader workspace into a coherent, governable, observable, executable system.

### 2.2 Rejected alternatives

#### A. SharedBrain as the complete end-user Agent OS product

This would give a strong single-product narrative, but it would collapse too many existing projects into one brand and create unnecessary overlap with DigitalBrainOS, eCOS, and MetaOS.

#### C. Symmetric dual-platform product

This would preserve both a control-plane and broader product-platform identity, but it would expand scope too early and blur the current strategic center of gravity.

## 3. Ecosystem role map

### 3.1 Strategic hierarchy

| Layer | Project role | Primary responsibility |
|---|---|---|
| Strategic umbrella | `DigitalBrainOS` | Long-horizon mission, family-of-projects control narrative, interfaces, standards |
| Runtime kernel + control plane | `SharedBrain` | Execution, routing, governance, approvals, observability, operator console, system truth wiring |
| Knowledge substrate | `KOS` | Cross-domain indexing, ontology, search, graph-backed knowledge access |
| Service convergence / ingress hub | `Agora`, `gateway` | Service registry, MCP convergence, routing entry, integration hub |
| Agent scheduling substrate | `agentmesh` | Agent orchestration infrastructure, capability SDK, model scheduling |
| Cognitive / methodology systems | `MetaOS`, `eCOS` | Cognitive protocols, human-AI decision systems, external cognition infrastructure |
| Tool and skill asset systems | `Forge`, `bos-skill-cli` | Tool registry, skill lifecycle, ecosystem assets and packaging |

### 3.2 Boundary rule

SharedBrain should **organize** the ecosystem rather than absorb it.

Preferred integration modes:

1. service registration
2. protocol adapters
3. BOS-URI surfaces
4. MCP or CLI integration
5. shared governance / observability contracts

Avoid defaulting to code-level repo unification unless a capability must become part of the canonical runtime kernel.

## 4. Product architecture blueprint

## 4.1 Layered product model

### L0 — External capability substrates

Projects outside SharedBrain remain independently valuable and operational:

- KOS provides knowledge infrastructure
- Agora / gateway provide convergence and routing entrypoints
- agentmesh provides scheduling infrastructure
- MetaOS / eCOS provide cognitive-method infrastructure
- Forge / bos-skill-cli provide tool and skill asset infrastructure

### L1 — SharedBrain runtime kernel

SharedBrain’s `nucleus/` + `organs/` remain the authoritative runtime kernel:

- control plane
- execution
- memory wiring
- governance
- approvals
- audit
- observability
- orchestration truth

This is where capability integration becomes system behavior rather than loose tooling.

### L2 — SharedBrain control plane

On top of the runtime kernel, SharedBrain exposes a unified operator-facing control layer:

- runtime console
- task submission and status
- approval workflow
- topology and health view
- routing and integration inspection
- governance and audit evidence

### L3 — Product surfaces

Only a small number of product faces should be active at this stage:

1. **Agent OS Runtime Console** — primary
2. future team / federation / research surfaces — secondary and later

## 4.2 Architecture rule set

1. **Substrates are not noise** — external projects remain part of the system map
2. **SharedBrain is the kernel + control plane** — not the universal replacement for all sibling projects
3. **Product surfaces must follow runtime truth** — the operator experience must be grounded in actual execution, approval, governance, and observability contracts
4. **Integration-first over merger-first** — adapters, registries, services, and protocols come before repository consolidation

## 5. Vision blueprint

### Vision-1 — SharedBrain as runtime truth for the ecosystem

Any integrated capability should be explainable through SharedBrain in terms of:

- what it is
- who owns it
- how it is governed
- how it is observed
- how it is invoked
- what blast radius it carries

### Vision-2 — SharedBrain as the daily operator console

SharedBrain should become the place where an operator can actually run the ecosystem:

- discover capabilities
- submit tasks
- observe execution
- inspect evidence
- approve or deny high-risk actions
- understand system topology and health

### Vision-3 — SharedBrain as future multi-project / multi-brain control nucleus

DigitalBrainOS holds the strategic umbrella, but SharedBrain should be the executable nucleus that can later expand toward:

- team-level control
- family / hive governance
- federated runtime coordination
- multi-project AI operations

## 6. Next-phase goal

The next phase should be defined as:

## **Runtime Console Productization for Ecosystem Control Plane**

The goal is not to add the largest number of new organs or abstractions. The goal is to make SharedBrain the **real operator control plane** for the Workspace ecosystem.

### 6.1 Phase objectives

1. **Unified capability map**
   - Build one authoritative capability map for KOS / Agora / gateway / agentmesh / MetaOS / eCOS / Forge / bos-skill-cli in SharedBrain terms.

2. **Unified control-plane verbs**
   - Standardize the operator language around verbs such as:
   - `submit`
   - `observe`
   - `approve`
   - `inspect`
   - `route`
   - `register`
   - `sync`
   - `govern`

3. **Unified integration model**
   - Classify each sibling project as one or more of:
   - substrate
   - service
   - registry
   - operator tool
   - method engine

4. **Unified operator journey**
   - Turn the core flow into a clear product chain:
   - discover capability
   - route task
   - observe execution
   - govern and approve
   - inspect evidence

5. **Unified architecture vocabulary**
   - Align product docs, architecture docs, active plans, and governance language around:
   - ecosystem control plane
   - runtime truth
   - operator console
   - substrate / service / registry boundaries

## 7. Non-goals for this phase

The following are explicitly out of scope for the next phase:

1. replacing all sibling projects with SharedBrain-native implementations
2. creating a large end-user “everything product” surface
3. forcing repo consolidation as the default integration strategy
4. expanding to multiple flagship product surfaces before the runtime console is mature

## 8. Success criteria

This phase is successful when:

1. SharedBrain has a stable and non-overlapping positioning inside the Workspace ecosystem
2. a newcomer can understand the role of each major sibling project from SharedBrain’s system map
3. the Agent OS Runtime Console has a clear operator-centered primary journey
4. SharedBrain documentation, architecture language, and next-phase goals all reinforce the same control-plane identity
5. the next implementation plan can decompose cleanly into bounded slices without needing to revisit product identity first

## 9. Risks and guardrails

### Risk: SharedBrain re-expands into an everything-app narrative

**Guardrail:** treat sibling projects as substrates and service domains first, not as forced internal modules.

### Risk: the operator console becomes a thin dashboard without system authority

**Guardrail:** all console work must remain grounded in runtime truth, approval flow, execution state, and governance evidence.

### Risk: architecture terminology diverges again

**Guardrail:** future planning must reuse the same vocabulary across product, architecture, and implementation artifacts.

## 10. Recommendation

The correct next move is to treat SharedBrain as the **runtime and control-plane core of the Workspace ecosystem**, then productize that reality through the **Agent OS Runtime Console** as the primary flagship surface.
