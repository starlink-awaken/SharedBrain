---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for SharedBrain as the family-aware runtime console stage inside the Workspace / DigitalBrainOS family.
Tags:
- architecture
- product
- runtime-console
- family-aware
- result-home
---

# SharedBrain Family-Aware Runtime Console Blueprint

## 🗺️ 位置与职责

本文件是 SharedBrain 的 journey-truth companion：它不重新定义 hierarchy truth，而是在 `49-workspace-product-line-blueprint.md` 之上说明 family entry 如何把工作交给 SharedBrain，SharedBrain 如何把工作交给 sibling systems，以及结果如何回到 result-home and evidence loop。

## 📁 路由表

- ecosystem control-plane model：`43-ecosystem-control-plane-model.md`
- workspace product-line blueprint：`49-workspace-product-line-blueprint.md`
- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- family runtime design spec：`../superpowers/specs/2026-05-24-family-aware-runtime-console-design.md`

## ✍️ 操作规范

- 先解释 first hop 与 handoff，再解释更细的 runtime surface。
- 不改变 umbrella truth 与 substrate ownership，只定义 journey handoff。
- result-home 必须带着 evidence / approval / memory / review 一起表述。

## 🔗 依赖关系

- 依赖 `43-ecosystem-control-plane-model.md`
- 依赖 `49-workspace-product-line-blueprint.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`
- 依赖 `docs/superpowers/specs/2026-05-24-family-aware-runtime-console-design.md`

## 1. Why this blueprint exists

`49-workspace-product-line-blueprint.md` already fixed hierarchy truth: `DigitalBrainOS` is the family umbrella, `SharedBrain` is the trusted runtime control plane, and sibling projects remain substrates or integrated systems.

What still needed a canonical answer was journey truth:

- where the default first hop lives
- how family entry hands work into SharedBrain
- when SharedBrain keeps the journey versus handing work to substrates
- how results return to a durable result-home instead of ending at stdout

This document provides that next-stage contract.

## 2. One-way-in handoff

`Workspace / DigitalBrainOS` owns the family umbrella narrative: it explains the overall promise, family boundaries, and why the system exists.

`SharedBrain` owns the governed runtime-stage first hop after that umbrella entry. This is the **one-way-in handoff**: family intent lands in SharedBrain, where intent becomes routable work, inspectable evidence, and governed execution.

Sibling systems still retain their own specialist entrypoints, but those remain specialist or fallback paths rather than the default first hop for the family-level story.

## 3. Family-aware operator journey

The canonical **family-aware operator journey** is:

1. **Enter family**
   - The user arrives through the Workspace / DigitalBrainOS umbrella story.
2. **Land in SharedBrain runtime console**
   - SharedBrain becomes the default operator-facing runtime stage.
3. **Discover or route capability**
   - SharedBrain decides which capability, substrate, or service path fits the work.
4. **Execute through sibling systems**
   - `agentmesh`, `Agora`, `KOS`, `MetaOS`, `eCOS`, `Forge`, or `bos-skill-cli` do their specialist work.
5. **Observe, approve, and inspect evidence**
   - SharedBrain exposes the runtime, governance, and evidence surfaces.
6. **Return to result-home**
   - The journey must end in a durable, reviewable result-home rather than an orphaned stdout artifact.

## 4. Result-home and evidence loop

SharedBrain must close the **result-home and evidence loop** for family journeys:

- execution results must have a durable home
- approval and governance decisions must remain inspectable
- evidence must remain attached to the journey, not lost in subsystem edges
- memory and review state must be available for follow-up work

This means SharedBrain is not just a router. It is the stage that makes the family journey legible, durable, and governable.

## 5. Boundary rules

1. SharedBrain is **not** the family umbrella.
2. SharedBrain is **not** the substrate itself.
3. SharedBrain **is** the family-aware runtime console stage.
4. Sibling systems remain specialist substrates, services, registries, or method engines.
5. No journey is complete if it stops at stdout without a result-home.

## 6. Relationship to the architecture packet

- `43-ecosystem-control-plane-model.md` answers ecosystem role truth.
- `49-workspace-product-line-blueprint.md` answers hierarchy truth.
- `50-family-aware-runtime-console-blueprint.md` answers journey truth: one-way-in handoff, family-aware operator journey, and the result-home/evidence-loop contract.

`51-operator-home-blueprint.md` extends journey truth into home truth: once SharedBrain has accepted the family handoff and routed work to substrates, operator value is completed only when results, evidence, and next actions converge back into a durable operator home.

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/50-family-aware-runtime-console-blueprint.md
python3 -m pytest tests/unit/test_family_aware_runtime_console_blueprint.py -q --override-ini="addopts="
```

## 📚 文档位置

- ecosystem role truth：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- hierarchy truth：`docs/20-architecture/49-workspace-product-line-blueprint.md`
- journey truth：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 family entry 与 runtime stage 的 handoff 变化时更新
- 当 result-home and evidence loop 的闭环定义变化时同步更新
- 修改后运行 `context_compiler --validate` 与 focused pytest
