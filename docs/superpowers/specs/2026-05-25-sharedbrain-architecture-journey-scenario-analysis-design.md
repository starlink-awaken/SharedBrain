---
Type: LeafNavigator
Status: DRAFT
Version: 1.0.0
Owner: '@Copilot'
Created: 2026-05-25
Updated: '2026-05-25'
Layer: L2
Domain: product-strategy
Summary: Design for a mixed-audience SharedBrain architecture analysis package covering current-state architecture, target-state convergence, user journey, and scenario mapping.
---

# SharedBrain Architecture, Journey, and Scenario Analysis Design

## 🗺️ 位置与职责

本设计定义一份面向 mixed audience 的分析输出：用一套统一叙事讲清 SharedBrain 的当前架构、目标态收敛方向、用户旅程主线和关键场景。它服务于“看懂现状 + 识别下一步收敛动作”，而不是直接改动 runtime 实现。

## 📁 路由表

- 仓库入口：`../../../README.md`
- root quick start：`../../../QUICKSTART.md`
- docs hub：`../../../docs/README.md`
- product baseline：`../../../PRODUCT_ARCHITECTURE.md`
- architecture packet：`../../../docs/20-architecture/40-vnext-layer-model.md`
- ecosystem model：`../../../docs/20-architecture/43-ecosystem-control-plane-model.md`
- family runtime blueprint：`../../../docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- operator-home blueprint：`../../../docs/20-architecture/51-operator-home-blueprint.md`
- flagship journey blueprint：`../../../docs/20-architecture/52-flagship-research-result-home-journey.md`
- user journey router：`../../../docs/01-users/03-tutorials/user-journeys-and-stories.md`
- active program：`../../../docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

## ✍️ 操作规范

- 明确区分 **代码事实**、**产品边界**、**用户旅程** 三个层次，不混写。
- 现状分析必须可追溯到当前 active docs 和实际入口文件。
- 目标态建议只覆盖与当前 active program 一致的收敛方向，不扩写 everything-app 叙事。
- 图和文字必须能被工程、产品、战略三类受众复用。

## 🔗 依赖关系

- 依赖仓库入口和 docs hubs 的 runtime-home / result-home 主路径叙事。
- 依赖 architecture packet 对物理层和产品层边界的正式说明。
- 依赖 current active program 对 convergence 方向的定义。

## 1. Problem

SharedBrain 的当前仓库已经具备较清晰的 runtime truth、product truth 和 flagship journey truth，但这些内容分散在 root docs、architecture docs、user docs 和 in-flight changes 中。需要一份可读、可讲、可复用的分析包，把以下问题一次讲清：

1. SharedBrain 在 Workspace / DigitalBrainOS family 中究竟处于什么位置
2. SharedBrain 自身的物理架构与控制面分层如何成立
3. 用户从哪里进入、如何完成 first meaningful task、结果如何回流
4. 哪些典型场景最能代表系统当前主线
5. 当前最重要的收敛问题与下一步建议是什么

## 2. Audience and output mode

本分析面向 **mixed audience**：

- **工程视角**：需要看清分层、模块、路由、治理边界
- **产品/运营视角**：需要看清入口、旅程、结果回流、场景闭环
- **战略/管理视角**：需要看清 SharedBrain 的定位、边界和演进重点

输出形式为：

- 一份主分析文档
- Mermaid 架构图与旅程图
- 场景表格 / 场景地图
- 现状与建议并列呈现

## 3. Analysis model

为避免把不同层次的问题混在一起，本分析固定使用三层抽象：

### 3.1 Physical / implementation layer

解释真实代码依赖和运行时边界：

`organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore`

用于回答：

- 系统实际上如何搭建
- 哪些边界是架构硬约束
- runtime kernel 的组成与职责是什么

### 3.2 Product / control-plane layer

解释 SharedBrain 的产品角色与生态边界：

`family umbrella -> SharedBrain runtime console / control plane -> sibling capability substrates`

用于回答：

- SharedBrain 拥有什么
- SharedBrain 集成什么
- sibling systems 在 narrative 中扮演什么角色

### 3.3 Journey / scenario layer

解释用户如何完成从入口到结果再到继续的主路径：

`entry -> submit -> route -> observe / approve -> inspect -> result-home -> continue`

用于回答：

- 用户如何走完整条路
- 哪些 surface 用户可见
- 哪些 backplane 只作为能力承载层出现

## 4. Deliverables

最终分析稿分成 4 个连续部分。

### 4.1 当前架构分析

内容包括：

- SharedBrain 在 family hierarchy 中的角色
- SharedBrain runtime kernel / control plane / product surface / external substrates 的边界
- 物理依赖律与控制面语义的对应关系

### 4.2 架构图

至少包含两张图：

1. **现状图**
   - 展示 family umbrella、SharedBrain、runtime kernel、external substrates 的当前边界
   - 表达 runtime-home / result-home 主路径如何落到当前 surface

2. **目标态图**
   - 展示 active program 期望收敛到的 runtime-home / operator-home / result-home continuation 关系
   - 明确入口收敛、journey convergence、surface contract 的目标态

### 4.3 用户旅程图

锁定 **research/result-home** 为主旅程，表达：

1. family / SharedBrain entry
2. runtime-home first hop
3. task submit / route
4. observe / inspect / approve 分支
5. result-home return
6. continue / recall / review loop

要求显式区分：

- user-facing surfaces
- control-plane actions
- sibling backplanes

### 4.4 场景地图 + 演进建议

分析至少覆盖以下场景：

- **S1 新用户 first-success**
- **S2 研究任务主线**
- **S3 治理审批场景**
- **S4 运维 / 观察场景**
- **S5 生态扩展场景**
- **S6 MCP / agent tool 场景**

每个场景使用统一结构：

- 目标用户
- 起点 / 入口
- 关键步骤
- 涉及模块与 surface
- 结果输出
- 治理 / 观测点
- 主要风险或当前收敛缺口

建议部分只采用以下格式：

`问题 -> 影响 -> 建议动作 -> 优先级`

## 5. Source basis

现状证据主要基于：

- `README.md`
- `QUICKSTART.md`
- `docs/README.md`
- `docs/01-users/README.md`
- `PRODUCT_ARCHITECTURE.md`
- `docs/20-architecture/40-vnext-layer-model.md`
- `docs/20-architecture/43-ecosystem-control-plane-model.md`
- `docs/20-architecture/50-family-aware-runtime-console-blueprint.md`
- `docs/20-architecture/51-operator-home-blueprint.md`
- `docs/20-architecture/52-flagship-research-result-home-journey.md`
- `docs/01-users/03-tutorials/user-journeys-and-stories.md`
- `docs/99-internal/05-wip/active/20260524-ecosystem-control-plane-program.md`

补充线索可来自当前工作树中正在推进的两条收敛：

- runtime-home / result-home / continue loop 的 root/docs surface convergence
- D-Gateway MCP structured response contract 的收敛

## 6. Non-goals

- 不直接修改 runtime code 或协议实现
- 不把 sibling repos 全量拉进单仓 narrative 重写
- 不生成大量低价值概念图
- 不把未来愿景误写成现状事实

## 7. Success criteria

如果最终分析稿达标，读者应该能在一份文档中回答以下问题：

1. SharedBrain 在 family 中的准确定位是什么
2. SharedBrain 的物理架构和控制面语义如何对应
3. 用户默认从哪里进入、怎样完成 first meaningful task
4. result-home 为什么是 completion point 而不是附加说明
5. 当前最重要的场景有哪些，各自涉及哪些模块与风险
6. 下一步应该优先收敛哪些 surface 和 contract

## 8. Validation

完成正式分析稿时，应检查：

- 文中现状描述是否都能追溯到当前 docs / code entrypoints
- 图中是否区分现状与目标态
- 场景是否都能映射回架构层和旅程层
- 建议是否都与 active program 对齐
- 文中没有 `TODO`、`TBD`、空泛建议或互相矛盾的表述

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/superpowers/specs/2026-05-25-sharedbrain-architecture-journey-scenario-analysis-design.md
```

## 📚 文档位置

- spec：本文件
- future analysis artifact：`docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md`

## 🔄 如何更新本文件

- 当分析受众、交付结构、或主旅程定义变化时更新
- 当 active program 主线变化时同步更新 source basis 和建议范围
- 修改后重新执行 `context_compiler --validate`
