---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Updated: '2026-05-28'
Authority: docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md
Layer: L2
Domain: docs
Summary: Active next-phase program for turning SharedBrain into the runtime console product surface and trusted runtime control plane inside the Workspace / DigitalBrainOS family umbrella.
Tags:
- active-program
- ecosystem-control-plane
- runtime-console
- productization
---

# Runtime Console Productization for Ecosystem Control Plane

## 🗺️ 位置与职责

本文件是当前主线 active program，负责把 SharedBrain 从“已有 runtime core”推进到“可日常操作的生态控制面”。它聚焦 capability map、control-plane verbs、integration model、operator journey 与 architecture vocabulary 的统一，不负责重新定义底层物理依赖律。
在产品叙事上，Workspace / DigitalBrainOS 是 family umbrella，SharedBrain 则是面向 operator 的 trusted runtime control plane。

## 📁 路由表

- 产品入口：`../../../../README.md`
- 产品架构：`../../../../PRODUCT_ARCHITECTURE.md`
- product companion：`../../../../docs/20-architecture/43-ecosystem-control-plane-model.md`
- capability map SSOT：`20260524-ecosystem-capability-map.yaml`
- workspace portfolio registry：`20260528-workspace-portfolio-registry.yaml`
- integration model SSOT：`20260524-ecosystem-integration-model.yaml`
- discovery surface SSOT：`20260524-ecosystem-discovery-surface.yaml`
- control-plane verbs taxonomy：`20260524-ecosystem-control-plane-verbs.yaml`
- unified operator journey：`20260524-ecosystem-operator-journey.yaml`
- approved design spec：`../../../../docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`
- next-stage family blueprint handoff：`../../../../docs/20-architecture/49-workspace-product-line-blueprint.md`
- next-stage family runtime blueprint：`../../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- next-stage operator-home blueprint：`../../../../docs/20-architecture/51-operator-home-blueprint.md`
- next-stage flagship journey blueprint：`../../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- 历史 active plan：`20260327-hive-next-phase-plan.md`

## ✍️ 操作规范

- 先统一词汇和 operator journey，再扩更多 surface。
- 先 integration-first，再讨论 merger-first。
- 先把治理、审批、可观测性入口说清楚，再启动更深的 runtime slice。
- 不把 SharedBrain 扩成 everything app。

## 🔗 依赖关系

- 依赖 `README.md`
- 依赖 `PRODUCT_ARCHITECTURE.md`
- 依赖 `docs/20-architecture/43-ecosystem-control-plane-model.md`
- 依赖 `docs/superpowers/specs/2026-05-24-sharedbrain-ecosystem-control-plane-design.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md
python3 -m pytest tests/unit/test_ecosystem_control_plane_positioning.py -q --override-ini="addopts="
```

## 📚 文档位置

- active program：本文件
- product companion：`docs/20-architecture/43-ecosystem-control-plane-model.md`
- 历史 active plan：`docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md`

## 🔄 如何更新本文件

- 当 phase goals、flagship surface、或 ecosystem role map 变化时更新。
- 当 operator journey 主链变化时，同步更新 README 与治理入口。
- 修改后运行 `context_compiler --validate`。

## 1. Phase title

**Runtime Console Productization for Ecosystem Control Plane**

## 2. Phase goals

1. **Unified capability map**
   - 用 SharedBrain 视角统一编目 KOS、Agora、gateway、agentmesh、MetaOS、eCOS、Forge、bos-skill-cli。
   - 第一份 machine-readable SSOT：`20260524-ecosystem-capability-map.yaml`
   - project cards 通过 `20260528-workspace-portfolio-registry.yaml` 冻结 family-level role map、journey role 与 capability references。

2. **Unified control-plane verbs**
   - 统一 `submit / observe / inspect / approve / route / register / sync / govern` 这组 operator 语言。
   - 第一份 machine-readable SSOT：`20260524-ecosystem-control-plane-verbs.yaml`

3. **Unified integration model**
   - 为 sibling projects 明确 substrate / service / registry / operator tool / method engine 分类。
   - 第一份 machine-readable SSOT：`20260524-ecosystem-integration-model.yaml`

4. **Unified operator journey**
   - 把 discover capability → route task → observe execution → govern / approve → inspect evidence 收束为清晰主路径。
   - 第一份 machine-readable SSOT：`20260524-ecosystem-operator-journey.yaml`
   - 当前 discovery projection：`20260524-ecosystem-discovery-surface.yaml`

5. **Unified architecture vocabulary**
   - 让 README、产品架构、架构 companion、active plan、PR/CI gates 使用同一套 control-plane 词汇。

6. **Next-stage narrative handoff**
   - 把 `49-workspace-product-line-blueprint.md` 作为下一阶段 narrative handoff 入口。
   - 明确 **family hierarchy truth**：Workspace / DigitalBrainOS = family umbrella；SharedBrain = trusted runtime control plane；sibling projects 继续保持 substrate / capability system 定位。
   - 明确 **one-way-in narrative handoff**：family umbrella 负责总叙事，SharedBrain 承接 operator-facing runtime path。
   - 收束 **result-home and evidence loop**：让 result-home、evidence、approval、observe 路径成为同一条 operator 闭环。

7. **Family journey truth**
   - 以 `50-family-aware-runtime-console-blueprint.md` 作为 family journey truth 的架构 companion。
   - 明确 **family-aware operator journey**：family entry → SharedBrain runtime console → substrate/service execution → result-home。
   - 明确 **one-way-in handoff**：umbrella entry 不直接替代 runtime stage，而是由 SharedBrain 承接 operator-facing execution path。
   - 明确 **result-home and evidence loop**：result、evidence、approval、memory、review 必须回到 SharedBrain 可解释的闭环。

8. **Operator-home truth**
   - 以 `51-operator-home-blueprint.md` 作为 operator-home truth 的架构 companion。
   - 明确 **operator home**：SharedBrain 不只是 runtime stage，还必须是 family durable home。
   - 明确 **result-home object truth**：result、evidence、approval、memory、review 必须附着在可回顾对象上。
   - 明确 **continue / recall / review loop**：完成任务后，用户要能继续、回顾、解释，而不是重新开始。

9. **Flagship family journey**
   - 以 `52-flagship-research-result-home-journey.md` 作为 flagship journey truth 的架构 companion。
   - 明确 **flagship research journey**：research/result-home journey 是 runtime-home activation chain 之后的第一条 family-complete scenario。
   - 明确 **activation boundary**：SharedBrain 先承接 `bin/bos init -> doctor -> daemon start -> task submit`，再回收结果并提供继续路径。
   - 明确 primary chain：`minerva + sophia + kronos + SSOT`。
   - 明确 `Agora` / `gateway` / MCP / plugin / federation` 是 supporting routing or growth surfaces。

10. **Workspace root truth sync**
   - 把 `~/Workspace` 根级 family narrative 与 SharedBrain host truth 对齐。
   - 明确 SharedBrain 是 family default host，而不是项目清单中的一个晚到选项。

11. **Runtime-home surface convergence**
   - 把 `README.md`、`QUICKSTART.md`、`docs/README.md`、`docs/01-users/README.md` 收成同一条 guided operator flow。
   - 让 runtime-home / result-home / continue loop 出现在真实入口，而不只出现在 architecture packet。

## 3. Non-goals

- 不做 everything-app 扩张
- 不默认发起 repo merger
- 不在本 phase 同时孵化多个旗舰 surface

## 4. Exit condition

本阶段完成时，SharedBrain 应该已经能被清晰解释为：**Workspace ecosystem control plane + Agent OS Runtime Console**，而不是一个模糊的“可能什么都做”的大集合。
