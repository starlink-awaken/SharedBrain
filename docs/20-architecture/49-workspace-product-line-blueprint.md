---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Workspace product-line companion that places SharedBrain below the DigitalBrainOS umbrella and above integrated capability substrates.
Tags:
- architecture
- product-line
- workspace
- sharedbrain
- digitalbrainos
---

## 0. 形式化摘要 ≝

```logic
Document(SharedBrainWorkspaceProductLineBlueprintV1) :
    Define(Goal)  : 给出 SharedBrain 在 DigitalBrainOS family umbrella 下的 workspace product-line 边界
    Define(Scope) : umbrella-to-workspace hierarchy, ownership rules, integration rules, substrate mapping
□ (Blueprint_Useful ↔ reviewers_can_explain_what_SharedBrain_must_own_vs_must_integrate_vs_must_not_build)
Constraint: "[!!] Keep SharedBrain below the umbrella layer and above capability substrates"
```

## 🗺️ 位置与职责

本文件是 SharedBrain 的 workspace product-line companion：它把 `DigitalBrainOS` 作为 family umbrella，把 `SharedBrain` 定位为 umbrella 之下的 workspace/control-plane product layer，并把 `agentmesh`、`agora`、`KOS` 明确放回 capability substrate / integrated system 层。

## 📁 路由表

- ecosystem control-plane model：`43-ecosystem-control-plane-model.md`
- ecosystem capability map：`44-ecosystem-capability-map.md`
- ecosystem integration model：`47-ecosystem-integration-model.md`
- discovery surface model：`48-discovery-surface-model.md`
- product baseline：`../../PRODUCT_ARCHITECTURE.md`

## ✍️ 操作规范

- 先讲 hierarchy，再讲 ownership / integration / exclusion rules。
- `DigitalBrainOS` 是 umbrella narrative，不是 SharedBrain runtime 的替代名字。
- `SharedBrain` 负责 workspace product orchestration，但不能下沉成每个 substrate 的重写者。
- 外部 capability systems 进入 SharedBrain 时必须通过 integration truth，而不是通过 everything-app 叙事被吞并。

## 🔗 依赖关系

- 依赖 `docs/20-architecture/43-ecosystem-control-plane-model.md`
- 依赖 `docs/20-architecture/44-ecosystem-capability-map.md`
- 依赖 `docs/20-architecture/47-ecosystem-integration-model.md`
- 依赖 `docs/20-architecture/48-discovery-surface-model.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/49-workspace-product-line-blueprint.md
python3 -m pytest tests/unit/test_workspace_product_line_blueprint.py -q --override-ini="addopts="
```

## 📚 文档位置

- umbrella / product hierarchy companion：`docs/20-architecture/49-workspace-product-line-blueprint.md`
- product/ecosystem role map：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- capability entry map：`docs/20-architecture/44-ecosystem-capability-map.md`
- integration truth：`docs/20-architecture/47-ecosystem-integration-model.md`
- discovery projection：`docs/20-architecture/48-discovery-surface-model.md`

## 🔄 如何更新本文件

- 当 umbrella narrative、workspace role、或 substrate mapping 变化时更新。
- 当 SharedBrain 的 must own / must integrate / must not build 边界发生调整时同步更新。
- 修改后运行 `context_compiler --validate` 与 focused pytest。

# SharedBrain Workspace Product-Line Blueprint

## 1. Family hierarchy truth

`DigitalBrainOS` 是 family umbrella：它提供项目族级别的叙事、组合方向与外部认知入口。

`SharedBrain` 是 umbrella 之下的 workspace product line：它不是 umbrella 本身，也不是 substrate 集合；它位于 family umbrella 之下、capability substrates 之上，负责把 runtime control plane、operator surface 与 ecosystem integration 收敛成一个可操作的 workspace experience。

更低一层仍然是 capability substrates 和 integrated systems，例如 `agentmesh`、`agora`、`KOS`。这些系统可以被 SharedBrain 暴露、治理、编排与解释，但不因此改变其原本的 owner 或 substrate 身份。

## 2. What SharedBrain must own

SharedBrain **must own** the workspace control-plane product responsibilities that make the family usable as one operator-facing system:

- canonical workspace runtime entry and operator surface
- control-plane orchestration, governance, approval, and evidence loop
- discovery, routing, and result-home level product experience
- product-layer narrative that explains how DigitalBrainOS capabilities become one coherent workspace

换句话说，SharedBrain 必须拥有的是 **workspace experience and control-plane composition**，而不是每个外部能力系统的内部实现。

## 3. What SharedBrain must integrate

SharedBrain **must integrate** external capability systems through explicit adapters, protocols, registries, and trust boundaries instead of merger-by-default:

- `agentmesh` as scheduling / execution substrate
- `agora` as service convergence / ingress layer
- `KOS` as knowledge substrate
- other sibling systems as registries, operator tools, or method engines when the control plane needs them

这种集成方式保证 `DigitalBrainOS` 仍可作为 umbrella narrative，而 `SharedBrain` 仍可作为 workspace product line，同时不破坏底层系统的独立演进。

## 4. What SharedBrain must not build

SharedBrain **must not build** shadow replacements for the capability substrates it depends on:

- it must not build a second `agentmesh` under SharedBrain branding
- it must not build a duplicate `agora` service-convergence stack inside the workspace layer
- it must not build a parallel `KOS` knowledge substrate just to claim end-to-end ownership
- it must not collapse the umbrella, workspace, and substrate layers into one everything-app story

边界原则很简单：SharedBrain 负责 workspace composition，不负责重造每个 substrate。

## 5. Product-line mapping

| Layer | System | Product-line role | SharedBrain posture |
| --- | --- | --- | --- |
| Umbrella | `DigitalBrainOS` | Family umbrella / strategic narrative | Sets the umbrella context above SharedBrain |
| Workspace product line | `SharedBrain` | Trusted runtime control plane and operator workspace | Owns workspace composition, governance, routing, evidence |
| Capability substrate | `agentmesh` | Agent scheduling and execution substrate | Integrated by SharedBrain; not reimplemented |
| Capability substrate | `agora` | Service convergence and ingress substrate | Integrated by SharedBrain; not reimplemented |
| Capability substrate | `KOS` | Knowledge substrate | Integrated by SharedBrain; not reimplemented |

## 6. Coherence rule for the architecture packet

`43-ecosystem-control-plane-model.md` 继续回答 SharedBrain 在 ecosystem role map 中的产品层定位，`44/47/48` 继续回答 capability / integration / discovery truth，而本文件补上 product-line hierarchy truth：`DigitalBrainOS` 在上，`SharedBrain` 在中，`agentmesh` / `agora` / `KOS` 在下。
