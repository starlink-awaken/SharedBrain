---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-24'
Authority: docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
Layer: L3
Domain: docs
Summary: Architecture companion for SharedBrain as the host of the flagship research/result-home family journey.
Tags:
- architecture
- flagship-journey
- research
- result-home
- backplane
---

# SharedBrain Flagship Research Result-Home Journey

## 🗺️ 位置与职责

本文件把 SharedBrain 定义为第一条 default family product path 的 host。它回答的问题是：哪条 journey 应该成为用户默认 first meaningful family task，以及 SharedBrain 和 sibling backplanes 在这条 canonical path 里分别扮演什么角色。

## 📁 路由表

- operator-home blueprint：`51-operator-home-blueprint.md`
- family runtime blueprint：`50-family-aware-runtime-console-blueprint.md`
- active program：`../99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`
- flagship journey design spec：`../superpowers/specs/2026-05-24-flagship-research-journey-design.md`

## ✍️ 操作规范

- 先锁定 first meaningful task，再讨论 secondary journeys。
- sibling systems 在这里首先按 journey backplanes 解释，而不是按 first-hop tools 解释。
- result-home continuation 必须比 execution routing 更显眼，因为它是 product completion point。

## 🔗 依赖关系

- 依赖 `51-operator-home-blueprint.md`
- 依赖 `50-family-aware-runtime-console-blueprint.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`
- 依赖 `docs/superpowers/specs/2026-05-24-flagship-research-journey-design.md`

## 1. First meaningful task

The first meaningful family task is the **research/result-home journey**. It best satisfies the Workspace product constitution: one way in, no dead ends, every output has a home, and stateful follow-up work.

## 2. Journey host

SharedBrain is the host of this canonical path. It receives the first research-oriented intent, explains the journey, routes work, exposes evidence, and becomes the durable home where the result returns.

## 3. Journey backplanes

The research/result-home journey uses sibling systems as **journey backplanes**:

- `pallas` as match and pipeline facade
- `minerva` as deep research engine
- `ontoderive` as derivation backplane
- `Agora` as routing and service mesh
- `KOS` as knowledge backplane

These systems are essential, but they are not the default first hop of the family story.

Runtime-stage handoff is defined in `50-family-aware-runtime-console-blueprint.md`, and the durable home that receives this journey is defined in `51-operator-home-blueprint.md`.

## 4. Continuation loop

The journey does not end when a report is produced. It completes only when the result returns to SharedBrain’s operator home, where the user can continue, recall, inspect, review, and extend the work.

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/52-flagship-research-result-home-journey.md
python3 -m pytest tests/unit/test_flagship_research_journey_blueprint.py -q --override-ini="addopts="
```

## 📚 文档位置

- journey truth：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- home truth：`docs/20-architecture/51-operator-home-blueprint.md`
- flagship path truth：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 family default path 变化时更新
- 当 research/result-home journey 的 host/backplane 分工变化时同步更新
- 修改后运行 `context_compiler --validate` 与 focused pytest
