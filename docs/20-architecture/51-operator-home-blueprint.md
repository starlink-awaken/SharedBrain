---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for SharedBrain as the durable operator home of the Workspace family.
Tags:
- architecture
- operator-home
- result-home
- review
- memory
---

# SharedBrain Operator Home Blueprint

## 🗺️ 位置与职责

本文件把 SharedBrain 从 “family-aware runtime console” 再推进为 “operator home”。它回答的问题是：当 execution、evidence 与 governance 已经发生之后，用户回到哪里继续、回顾、解释和复用这些结果。

## 📁 路由表

- family runtime blueprint：`50-family-aware-runtime-console-blueprint.md`
- workspace product-line blueprint：`49-workspace-product-line-blueprint.md`
- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- operator-home design spec：`../superpowers/specs/2026-05-24-operator-home-design.md`

## ✍️ 操作规范

- 先定义 home 与 object，再讨论可能的 UI / dashboard / inbox surface。
- result-home 必须是产品对象，不只是文档原则。
- continue / recall / review loop 必须能覆盖 research/result-home journey。

## 🔗 依赖关系

- 依赖 `50-family-aware-runtime-console-blueprint.md`
- 依赖 `49-workspace-product-line-blueprint.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`
- 依赖 `docs/superpowers/specs/2026-05-24-operator-home-design.md`

## 1. Operator home definition

SharedBrain is the durable **operator home** of the Workspace family: the place users return to after execution to inspect results, evidence, history, and next actions.

## 2. Result-home object truth

Each completed family journey must produce a **result-home object** that carries:

- result summary
- evidence
- approval context
- memory links
- review state

This object is what makes “Every output must have a home” real at the SharedBrain layer.

## 3. Continue / recall / review loop

The operator home must support a **continue / recall / review loop**:

- **continue** the work without restarting from raw tool entrypoints
- **recall** prior outcomes and their context
- **review** the history, evidence, and decisions attached to the result-home object

## 4. Flagship journey

The first flagship journey for operator-home truth is the **research/result-home journey**. It best matches the Workspace product constitution: the user starts with a goal, gets a result, and comes back to a durable place for follow-up work.

## 5. Relationship to runtime truth

`50-family-aware-runtime-console-blueprint.md` defines how SharedBrain accepts the family handoff and routes work. This file defines what must happen after that routing succeeds: results, evidence, and next actions converge back into the operator home instead of dispersing into subsystem boundaries.

`52-flagship-research-result-home-journey.md` extends operator-home truth into product-path truth: it selects the first meaningful family task, defines SharedBrain as the journey host, and frames sibling systems as journey backplanes rather than first-hop destinations.

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/51-operator-home-blueprint.md
python3 -m pytest tests/unit/test_operator_home_blueprint.py -q --override-ini="addopts="
```

## 📚 文档位置

- hierarchy truth：`docs/20-architecture/49-workspace-product-line-blueprint.md`
- journey truth：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- home truth：`docs/20-architecture/51-operator-home-blueprint.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 operator home 的对象模型变化时更新
- 当 continue / recall / review loop 的产品含义变化时同步更新
- 修改后运行 `context_compiler --validate` 与 focused pytest
