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

本文件把 SharedBrain 定义为第一条 default family product path 的 host。它回答的问题是：在 **runtime-home activation chain** 之后，哪条 journey 应该成为 family 的第一条完整高价值场景，以及 SharedBrain 和 sibling systems 在这条 canonical path 里分别扮演什么角色。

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

## 1. Flagship scenario after activation

The flagship research/result-home journey begins **after** the runtime-home activation chain:
`bin/bos init -> bin/bos doctor -> bin/bos daemon start -> bin/bos task submit`.

That activation chain gets the operator into SharedBrain. The flagship journey is the first family-complete scenario that starts from that activated runtime home and returns to a durable result-home.

## 2. Journey host

SharedBrain is the host of this canonical path. It receives the first research-oriented intent, explains the journey, routes work, exposes evidence, and becomes the durable home where the result returns.

## 3. Primary and supporting systems

The primary flagship chain is:

- `minerva` as deep research engine
- `sophia` as symbolic reasoning backplane
- `kronos` as ingestion edge
- `SSOT` as truth sink and durable knowledge home

Supporting but non-primary surfaces include:

- `Agora` as routing and service-access surface
- `gateway` as ingress wrapper
- MCP / plugin / federation as opt-in growth surfaces

These systems are important, but they are not the story-defining primary chain of the flagship journey.

Runtime-stage handoff is defined in `50-family-aware-runtime-console-blueprint.md`, and the durable home that receives this journey is defined in `51-operator-home-blueprint.md`.

## 4. Continuation loop

The journey does not end when a report is produced. It completes only when the result returns to SharedBrain’s operator home, where the user can continue, recall, inspect, review, and extend the work.

## ✅ 验证与测试

```bash
python3 organs/D_Logos/organs/context_compiler.py --validate docs/20-architecture/52-flagship-research-result-home-journey.md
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
