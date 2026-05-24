---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for making research/result-home the first flagship SharedBrain family journey.
---

# SharedBrain Flagship Research Journey Design

## 🗺️ 位置与职责

本文件把 SharedBrain 从 operator-home truth 再推进到 flagship-path truth。重点不再是 home 是否存在，而是 family 默认第一条完整路径究竟是什么。

## 📁 路由表

- 产品入口：`../../../README.md`
- 产品架构：`../../../PRODUCT_ARCHITECTURE.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- flagship journey blueprint：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 只定义第一条 flagship path，不并行展开 status / orchestration / packaging。
- 把 sibling repos 优先解释为 backplanes，不是 default first-hop tools。
- product completion point 必须仍然落在 result-home continuation，而不是 subsystem output。

## 🔗 依赖关系

- 依赖 `PRODUCT_VISION.md` 与 `USER_JOURNEY.md` 提供最强的 research/result-home product signal
- 依赖 `51-operator-home-blueprint.md` 提供 home truth
- 被 `52-flagship-research-result-home-journey.md` 与后续 implementation plan 使用

## 1. Problem

SharedBrain 已经有 hierarchy、journey 与 home truth，但 עדיין没有一条被正式定义的 first meaningful family path。没有这条 path，SharedBrain 仍然像一个 well-positioned product layer，而不是 family 的默认 product experience。

## 2. Design decision

The first flagship family journey becomes **research → result-home → continue**, hosted by SharedBrain.

## 3. Core contract

- SharedBrain is the journey host
- `pallas` / `minerva` / `ontoderive` / `Agora` / `KOS` are journey backplanes
- the journey ends in a durable result-home and next-step loop

## 4. Success criteria

This design is successful when reviewers can answer:

- why research/result-home is the best default path
- why SharedBrain hosts the journey instead of deferring first hop to sibling tools
- how sibling systems support the path without replacing SharedBrain as the product host

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-flagship-research-journey-design.md
```

## 📚 文档位置

- 产品入口：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- home truth：`docs/20-architecture/51-operator-home-blueprint.md`
- flagship path truth：`docs/20-architecture/52-flagship-research-result-home-journey.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 family 默认 flagship path 变化时更新
- 当 backplane role map 变化时同步更新
- 修改后运行 `context_compiler --validate`
