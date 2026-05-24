---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-24
Updated: '2026-05-24'
Layer: L1
Domain: product-strategy
Summary: Design for making SharedBrain the family-aware runtime console stage inside the Workspace / DigitalBrainOS family.
---

# SharedBrain Family-Aware Runtime Console Design

## 🗺️ 位置与职责

本文件把 SharedBrain 从“hierarchy truth 已明确”推进到“journey truth 已明确”的阶段。它回答的核心问题不再只是 “SharedBrain 相对 sibling projects 是什么”，而是 “为什么 family entry 会落到 SharedBrain，以及这一步如何闭合 journey”。

## 📁 路由表

- 产品入口：`../../../README.md`
- 产品架构：`../../../PRODUCT_ARCHITECTURE.md`
- family hierarchy companion：`../../../docs/20-architecture/49-workspace-product-line-blueprint.md`
- family runtime blueprint：`../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 先定义 SharedBrain 在 family journey 中承接哪一段，再讨论更多 surface。
- 保持 umbrella / runtime stage / substrate 三层分离，不把它们写成同一层。
- result-home 必须与 evidence / approval / memory / review 一起定义，避免再次回到 stdout 断点。

## 🔗 依赖关系

- 依赖 `PRODUCT_VISION.md` 提供 one-way-in / no-dead-ends / result-home / stateful-by-design 原则
- 依赖 `README.md` 与 `PRODUCT_ARCHITECTURE.md` 提供当前 SharedBrain 产品基线
- 依赖 `49-workspace-product-line-blueprint.md` 提供 hierarchy truth
- 被 `50-family-aware-runtime-console-blueprint.md` 与后续 implementation plan 使用

## 1. Problem

SharedBrain already has a stable role as the trusted runtime control plane, but it still needs a product contract for:

- one-way-in handoff from family umbrella to runtime stage
- family-aware operator journey across sibling systems
- result-home and evidence loop after execution

Without this contract, SharedBrain risks staying as a well-positioned runtime core without becoming a complete operator-facing stage.

## 2. Design decision

SharedBrain becomes the **family-aware runtime console** for the Workspace / DigitalBrainOS family.

That means:

- the umbrella story stays above SharedBrain
- substrates stay below SharedBrain
- SharedBrain becomes the governed runtime stage where intent becomes work, work becomes evidence, and evidence returns to durable result-home outcomes

## 3. Core contract

1. **Family entry frames the promise**
   - Workspace / DigitalBrainOS explains the family-level story.
2. **SharedBrain owns the runtime-stage first hop**
   - It is the default operator-facing stage.
3. **Sibling systems remain specialist execution systems**
   - They keep their own domain roles.
4. **Every journey must return to a result-home**
   - No dead ends at stdout.

## 4. Primary journey

The primary journey becomes:

`enter family → land in SharedBrain → discover/route capability → execute through substrates → observe/approve/inspect → return to result-home`

## 5. Non-goals

- redefining the umbrella
- rebuilding substrates inside SharedBrain
- launching multiple flagship journeys in parallel

## 6. Success criteria

This design is successful when reviewers can answer:

- why the default first hop is SharedBrain rather than any sibling tool
- when SharedBrain hands the journey to specialist systems
- how the system avoids dead ends by returning to result-home and evidence loop

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-24-family-aware-runtime-console-design.md
```

## 📚 文档位置

- 产品入口：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- hierarchy truth：`docs/20-architecture/49-workspace-product-line-blueprint.md`
- journey truth：`docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- active program：`docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## 🔄 如何更新本文件

- 当 family entry / runtime stage / substrate handoff 模型变化时更新
- 当 result-home and evidence loop 的产品闭环定义变化时同步更新
- 修改后运行 `context_compiler --validate`
