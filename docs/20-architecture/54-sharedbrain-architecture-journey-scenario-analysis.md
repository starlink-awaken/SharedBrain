---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-25'
Authority: docs/superpowers/specs/2026-05-25-sharedbrain-architecture-journey-scenario-analysis-design.md
Layer: L3
Domain: docs
Summary: Mixed-audience analysis of SharedBrain current-state architecture, target-state convergence, user journey, and scenario map.
---

# SharedBrain Architecture, Journey, and Scenario Analysis

## 🗺️ 位置与职责

本文件把 SharedBrain 的 current-state architecture、target-state convergence、user journey 与 scenario map 放到同一份 mixed-audience analysis 里，供架构、产品与治理读者共享同一份收敛视图。

## 📁 路由表

- architecture router：`README.md`
- current-state layer packet：`40-vnext-layer-model.md`
- family runtime / result-home packet：`50-family-aware-runtime-console-blueprint.md`
- operator-home packet：`51-operator-home-blueprint.md`
- flagship journey packet：`52-flagship-research-result-home-journey.md`
- design authority：`../superpowers/specs/2026-05-25-sharedbrain-architecture-journey-scenario-analysis-design.md`

## ✍️ 操作规范

- current-state, target-state, journey, and scenario language 必须保持同一条 SharedBrain 主线叙事。
- family umbrella、runtime-home、result-home、continue loop 等关键词必须与 companion docs 对齐。
- 新增 scenario 或 convergence recommendation 时，优先补充同一文档，不拆成新的过程稿。

## 🔗 依赖关系

- 依赖 `README.md`
- 依赖 `40-vnext-layer-model.md`
- 依赖 `50-family-aware-runtime-console-blueprint.md`
- 依赖 `51-operator-home-blueprint.md`
- 依赖 `52-flagship-research-result-home-journey.md`
- 依赖 `docs/superpowers/specs/2026-05-25-sharedbrain-architecture-journey-scenario-analysis-design.md`

This page synthesizes the active packet rather than redefining it: `50` provides runtime-stage truth, `51` provides operator-home truth, and `52` provides flagship path truth. This document combines those truths into a current-state / target-state / scenario view.

## Current-State Architecture Analysis

SharedBrain currently operates as the **trusted runtime control plane** inside the Workspace / DigitalBrainOS family umbrella. Its physical runtime law remains `organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore`, while its product-facing role is `family umbrella -> SharedBrain runtime console / control plane -> sibling capability substrates`.

The current repository truth already distinguishes three layers:

1. **Runtime kernel** — routing, execution, governance, approvals, observability
2. **Control plane** — submit / observe / inspect / approve / register / sync / govern
3. **Product surface** — root docs, quickstart, CLI, daemon, MCP, and result-home narrative

## Current-State Architecture Diagram

```mermaid
flowchart TB
    FAMILY["DigitalBrainOS / Workspace family umbrella"] --> SB["SharedBrain runtime console"]
    SB --> CP["SharedBrain control plane"]
    CP --> RK["SharedBrain runtime kernel"]
    RK --> ORG["organs/D-*"]
    ORG --> MK["Z-Microkernel"]
    MK --> CORE["Z-Core"]
    CORE --> SPORE["Z-Spore"]
    CP -. integrates .-> SUB["Sibling capability substrates"]
    SUB --> AGENTMESH["agentmesh / Agora / KOS / MetaOS / eCOS / Forge"]
```

## Target-State Convergence Analysis

The active program is converging SharedBrain toward a clearer **runtime-home -> result-home -> continue loop**. The intended target state is not a new runtime dependency graph; it is a surface convergence where root entry docs, control-plane verbs, result-home objects, and operator-home continuation all tell the same story.

## Target-State Convergence Diagram

```mermaid
flowchart LR
    ENTRY["family entry"] --> HOME["SharedBrain runtime-home"]
    HOME --> SUBMIT["submit / route"]
    SUBMIT --> OBSERVE["observe / inspect"]
    OBSERVE --> APPROVE["approve when needed"]
    APPROVE --> RESULT["result-home"]
    RESULT --> CONTINUE["continue loop"]
    SUBMIT -. uses .-> BACKPLANES["sibling capability substrates"]
```

## User Journey

The default first meaningful task is the **research/result-home** journey. The operator should enter through SharedBrain, submit intent through the runtime-home surface, follow execution and governance through the control plane, and return to a durable result-home where the work can continue.

## User Journey Diagram

```mermaid
journey
    title SharedBrain research/result-home journey
    section Entry
      Family or SharedBrain entry: 4: User
      Runtime-home orientation: 5: User, SharedBrain
    section Work
      Task submit: 5: User, SharedBrain
      Route to execution and backplanes: 4: SharedBrain, SiblingSystems
      Observe and inspect: 4: User, SharedBrain
      Approve when required: 3: User, Governance
    section Completion
      Result-home return: 5: User, SharedBrain
      Continue loop: 5: User, SharedBrain
```

## Scenario Map

| Scenario | Primary user | Entry | Main surfaces | Result | Key risk |
|---|---|---|---|---|---|
| **S1 新用户 first-success** | New user | `QUICKSTART.md` | CLI + docs | first result-home | onboarding surface drift |
| **S2 研究任务主线** | Operator / researcher | SharedBrain runtime-home | control plane + backplanes | evidence-backed result-home | journey fragmentation |
| **S3 治理审批场景** | Governance owner | approval queue | approval / inspect | approved or rejected action | hidden governance branch |
| **S4 运维 / 观察场景** | Operator / SRE | pulse / health / topology | observability surfaces | operational clarity | visibility gaps |
| **S5 生态扩展场景** | Ecosystem extender | docs + packaging guidance | integration surfaces | governed ecosystem growth | everything-app drift |
| **S6 MCP / agent tool 场景** | Agent / tool builder | MCP / CLI entry | structured tool responses | machine-readable execution path | unstructured surface contracts |

## Convergence Recommendations

1. **Problem:** root/docs/help surfaces still converge in multiple places  
   **Impact:** users can enter the right product path but still lose the canonical next step  
   **Action:** align root docs, user docs, and help prose around one runtime-home story  
   **Priority:** P0

2. **Problem:** result-home is defined architecturally but not yet uniformly surfaced  
   **Impact:** completion can still feel like stdout rather than durable product state  
   **Action:** make result-home and continue loop explicit in all primary entry surfaces  
   **Priority:** P0

3. **Problem:** MCP and CLI surfaces still vary in response structure and narrative wording  
   **Impact:** agent-facing control-plane contracts remain harder to reason about  
   **Action:** keep converging structured response contracts and shared verb language  
   **Priority:** P1

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md
python3 -m pytest tests/unit/test_sharedbrain_architecture_journey_analysis_doc.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- architecture router：`docs/20-architecture/README.md`
- current-state packet：`docs/20-architecture/40-vnext-layer-model.md`
- runtime / result-home packet：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- operator-home packet：`docs/20-architecture/51-operator-home-blueprint.md`
- flagship journey packet：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- mixed analysis companion：`docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md`

## 🔄 如何更新本文件

- 当 SharedBrain current-state or target-state convergence 发生变化时同步更新对应分析段落与图。
- 当 runtime-home / result-home / continue loop 叙事变化时同步更新 journey 与 scenario map。
- 修改后运行 `context_compiler --validate` 与 focused pytest。
