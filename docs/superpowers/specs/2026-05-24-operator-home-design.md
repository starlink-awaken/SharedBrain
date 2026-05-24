---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for making SharedBrain the durable operator home of the Workspace / DigitalBrainOS family.
---

# SharedBrain Operator Home Design

## 🗺️ 位置与职责

本文件把 SharedBrain 从 runtime-stage truth 推进到 operator-home truth。重点不再是“任务如何被路由”，而是“任务结束后，用户回到哪里继续下一步”。

## 📁 路由表

- 产品入口：`../../../README.md`
- 产品架构：`../../../PRODUCT_ARCHITECTURE.md`
- family runtime blueprint：`../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 先定义 operator home 的对象模型，再讨论 future UI。
- result-home 需要变成 SharedBrain 的产品对象，而不是只停留在产品原则。
- 优先围绕 research/result-home journey 收敛，而不是并行定义多条旗舰 journey。

## 🔗 依赖关系

- 依赖 `PRODUCT_VISION.md` 中的 one-way-in / no-dead-ends / result-home / stateful-by-design 原则
- 依赖 `50-family-aware-runtime-console-blueprint.md` 提供 journey truth
- 被 `51-operator-home-blueprint.md` 与后续 implementation plan 使用

## 1. Problem

SharedBrain 已经拥有 runtime-stage truth，但用户还没有一个 durable post-execution home。结果、证据、审批、记忆与 review 仍然更像散落在控制面周边，而不是回到一个统一的 operator-facing home。

## 2. Design decision

SharedBrain becomes the **operator home**: the durable place where family journeys land after execution and where result-home objects remain recallable, inspectable, and continue-able.

## 3. Core contract

- result-home becomes an explicit object, not just a principle
- evidence, approval, memory, and review attach to that object
- users can continue, recall, inspect, and review from the same home

## 4. Flagship journey

The first flagship journey is the **research/result-home journey**.

## 5. Success criteria

This design is successful when reviewers can answer:

- why SharedBrain is the best durable home rather than any sibling tool
- what a result-home object contains
- how users continue, recall, and review without restarting from raw subsystem entrypoints

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-operator-home-design.md
```

## 📚 文档位置

- 产品入口：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- journey truth：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- home truth：`docs/20-architecture/51-operator-home-blueprint.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 operator home 的定义变化时更新
- 当 result-home object truth 或 flagship journey 变化时同步更新
- 修改后运行 `context_compiler --validate`
