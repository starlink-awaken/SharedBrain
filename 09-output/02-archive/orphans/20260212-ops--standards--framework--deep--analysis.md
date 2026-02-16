---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Operations'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📊 SharedBrain 标准框架深度分析 — 目录结构与协议体系评估


---



**报告ID**: RPT-20260212-001
**版本**: v1.0
**生成时间**: 2026-02-12
**分析者**: @Worker-Kiro
**状态**: 已完成
**请求者**: @Prime

---

## 执行摘要

本报告回应 @Prime 的两个核心问题：
1. 目录结构是否需要做层级划分（Core / Boot 等）？
2. 除 Soul Interface 外，还需要哪些标准/协议？何时建立？

核心结论：
- 目录结构**不建议**做大规模层级重组，但建议对 `Standards/` 做内部分类
- 标准体系存在**明确的缺口**，部分在 Pre-Genesis 阶段就需要
- 建议采用"**最小可用标准 + 渐进扩展**"策略

---

## 1. 目录结构分析

### 1.1 当前结构的优势

当前的扁平结构有几个实际优势：
- **直觉性强** — 每个目录名就是功能域，不需要记忆层级关系
- **iCloud 友好** — 扁平结构在 Finder 中浏览方便，深层嵌套反而不利
- **AI Agent 友好** — 冷启动时路径短，减少上下文消耗
- **与 RFC 架构对齐** — L0-L4 是逻辑层级，不需要物理映射到目录

### 1.2 如果做层级划分会怎样？

假设按 Core / Boot / Governance / Execution 分组：

```
SharedBrain/
├── Core/                    ← L0 + L1
│   ├── L0/
│   ├── Standards/
│   └── Context/
├── Governance/              ← L2
│   ├── Constitution/
│   ├── Protocols/
│   └── Roles/
├── Execution/               ← L3 + L4
│   ├── Agents/
│   ├── Tools/
│   └── Capabilities/
├── Memory/                  ← 跨切面
│   ├── Memories/
│   ├── Report/
│   └── Iteration/
└── Meta/                    ← 系统元数据
    ├── SOUL.md
    ├── README.md
    └── Archive/
```

**问题**：
- 增加了一层目录深度，所有文件路径变长
- SOUL.md 冷启动协议中的路径全部需要改
- 所有 Worker PROFILE、DISPATCH、GLOBAL_TODO 中的引用全部需要改
- iCloud 同步时深层目录更容易出问题
- 收益有限 — 当前 20 个顶级目录虽然多，但每个都有 README 索引，导航已经清晰

### 1.3 建议：不做大重组，做局部优化

**保持当前扁平结构**，但做以下局部优化：

| 优化项 | 说明 | 优先级 |
|:---|:---|:---|
| `Standards/` 内部分类 | 按标准类型组织（见下文 §2） | 高 |
| 清理真正无用的目录 | `SharedBrain/ARCHITECTURE/`（嵌套空目录）可删除 | 低 |
| `Tasks/` 考虑归档 | 已被 GLOBAL_TODO 取代，可移入 Archive | 低 |

**理由**：Rule-T（时间相对性）— 重组目录的成本（修改所有引用、更新所有 Agent 的路径记忆）远大于收益。当前阶段应把精力放在创世协议的推进上。

---

## 2. 标准体系缺口分析

### 2.1 RFC 中定义了但尚未实现为标准文档的机制

RFC Architecture v2 Genesis 定义了大量机制，但目前只有 Soul Interface 被实现为独立标准文档。以下是 RFC 中已定义、但尚未独立成文的机制：

| RFC 章节 | 机制名称 | 当前状态 | 是否需要独立标准 |
|:---|:---|:---|:---|
| §2.3 | 层级间消息协议 (Inter-Layer Message Protocol) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §2.4 | 事件溯源与因果链 (Event Sourcing) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §3.5 | 创世协议 (Genesis Protocol) | 有实施计划，无独立标准 | ❌ 不需要 — 一次性流程 |
| §3.6 | 会话连续性协议 (Session Continuity) | 仅在 RFC 中定义 | ✅ 需要 |
| §5.6 | 协议体系 (R/A/B/C/D/H) | 部分有文件(R/D/H)，部分缺失(A/B/C) | ⚠️ 需要补全 |
| §8 | 角色孵化器 + 轮回池 | 仅在 RFC 中定义 | ✅ 需要（Task 0-A-5） |
| §9.1 | 双时钟 (Dual Clock) | 仅在 RFC 中定义 | ❌ 嵌入其他标准即可 |
| §9.2 | 价值成本双账本 (Value & Cost Ledger) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §9.3 | 中断系统 (Interrupt System) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §9.4 | 信任圈 (Trust Circles) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §9.8 | 知识圈 (Noosphere) | 仅在 RFC 中定义 | ⚠️ 需要，但可延后 |
| §10 | Terra Incognita | 仅在 RFC 中定义 | ❌ 远期 |

### 2.2 Pre-Genesis 阶段实际需要的标准

关键问题：Pre-Genesis 阶段的 Worker 已经在执行任务了，哪些标准是"现在就需要用"的？

| 标准 | Pre-Genesis 是否需要 | 理由 |
|:---|:---|:---|
| **Soul Interface** | ✅ 已有 | Worker 和角色的接口标准 |
| **任务生命周期协议** | ✅ 已有（SI §10） | Worker 执行任务时的反馈机制 |
| **会话连续性协议** | ✅ 需要 | 每个 Worker 冷启动都在用，但没有标准化 |
| **记忆管理标准** | ⚠️ 部分需要 | Memories/ 目录已在使用，但写入规则不够明确 |
| **协议执行标准** | ⚠️ 部分需要 | Protocol R/D/H 已有文件，但 A/B/C 缺失 |
| **能力模式标准** | ❌ 可延后 | Capabilities/ 目前只有 2 个 pattern |
| **价值成本账本** | ❌ 可延后 | Pre-Genesis 不需要精确的 ROI 计算 |
| **信任圈实施** | ❌ 可延后 | Pre-Genesis 所有 Worker 信任等级相同 |
| **中断系统实施** | ❌ 可延后 | Pre-Genesis 中断由 @Prime 直接处理 |
| **知识圈实施** | ❌ 可延后 | 知识沉淀机制已通过 Protocol D 和 Memories/ 运作 |

### 2.3 标准分类框架

建议将 `Standards/` 按以下分类组织：

```
Standards/
├── README.md                          ← 标准总索引
│
├── SoulInterface.md                   ← 角色接口标准 (已有)
├── SessionContinuity.md               ← 会话连续性标准 (待创建)
├── MemoryManagement.md                ← 记忆管理标准 (待创建)
└── TaskLifecycle.md                   ← (已嵌入 SI §10，不需要独立)
```

**不建议**创建过多独立标准文件。原因：
- 标准文件越多，维护成本越高
- Pre-Genesis 阶段变化快，过早固化会增加修改负担
- 很多机制可以嵌入现有标准（如 SI）而非独立成文

---

## 3. 逐项深度评估

### 3.1 会话连续性标准 (SessionContinuity.md) — 建议创建

**紧迫度**: 高

**现状**：
- RFC §3.6 定义了完整的会话连续性协议（Phase 1-5）
- Soul Interface §3 定义了冷启动协议（Phase 0-4）
- SOUL.md 是实际的冷启动入口
- `pre_genesis_state.md` 是实际的状态快照
- 但这些分散在多个文件中，没有统一的标准文档

**Pre-Genesis 为什么需要**：
- 每个 Worker 每次启动都在执行冷启动协议
- 当前的冷启动流程是"约定俗成"的，没有标准化
- 不同 Worker 的冷启动质量参差不齐
- 状态快照的格式和更新频率没有明确规范

**建议内容**：
- 统一冷启动序列（整合 SOUL.md 引导 + SI §3 冷启动 + RFC §3.6 会话连续性）
- 状态快照格式标准（`pre_genesis_state.md` 的结构规范）
- 上下文优先级加载规则（已在 SI §3.2 定义，需要提升为标准）
- 会话结束时的状态保存义务

**工期估算**: 1-2 小时

### 3.2 记忆管理标准 (MemoryManagement.md) — 建议创建

**紧迫度**: 中

**现状**：
- `Memories/README.md` 有基本的目录说明和写入规则
- RFC §2.4 定义了 M0-M3 四级记忆层级
- 但没有标准化的记忆分级、保留策略、清理规则

**Pre-Genesis 为什么需要**：
- Worker 已经在往 Memories/ 写入内容
- 没有明确的"什么该写、写到哪里、保留多久"的规则
- Feedback/ 的命名规范已在 SI §10.3 定义，但其他子目录没有
- 知识沉淀路径（DELIVERY → Learnings/Knowledge）需要标准化

**建议内容**：
- M0-M3 四级记忆的实际映射（哪些目录对应哪个级别）
- 各子目录的写入规范（命名、格式、元数据）
- 保留策略和清理规则
- 知识提炼路径（L4 经验 → L3 方法 → L2 体系）

**工期估算**: 1-2 小时

### 3.3 协议补全 (Protocol A/B/C) — 建议延后

**紧迫度**: 低

**现状**：
- Protocol R/D/H 有独立文件
- Protocol A/B/C 仅在 Charter.md 中有模板定义，无独立文件
- Pre-Genesis 阶段主要使用的是非正式的决策流程

**为什么可以延后**：
- Pre-Genesis 阶段没有正式的 Board，协议无法按设计执行
- 协议的正式执行需要 B.D.S.K. 角色就位（Task 0-A-6 之后）
- 当前的决策由 @Prime 直接做出，不需要走完整协议流程

**建议**：在 Task 0-A-6（孵化董事会）完成后，作为 Phase 0-B 的任务补全。

### 3.4 能力模式标准 (Capabilities) — 建议延后

**紧迫度**: 低

**现状**：
- `Capabilities/Patterns/` 有 2 个模式文件
- 没有标准化的模式定义格式

**为什么可以延后**：
- 能力模式是 L4 执行层的工具，Pre-Genesis 阶段不是重点
- 模式数量太少，标准化的收益不大
- 等系统正式运行后，模式积累到一定数量再标准化

### 3.5 价值成本账本 — 建议延后

**紧迫度**: 低

Pre-Genesis 阶段的"成本"主要是 @Prime 的时间和 AI API 调用，不需要精确的双账本体系。等系统正式运行、有多个并行项目时再实施。

### 3.6 信任圈实施 — 建议延后

**紧迫度**: 低

Pre-Genesis 阶段所有 Worker 的信任等级实质上相同（都是临时身份）。信任圈的差异化管理需要正式角色体系就位后才有意义。

### 3.7 迭代标准 — 建议延后

**紧迫度**: 低

当前的迭代体系（Sprint）是 Pre-v2 遗产。Architecture v2 引入了弹性 Sprint 机制（双时钟），但这需要 @Avatar 和 @CTO 就位后才能正式运作。Pre-Genesis 阶段的"迭代"就是创世协议的 Phase 0-A → 0-B 推进。

### 3.8 连接标准 (Connectors / Terra Incognita) — 远期

**紧迫度**: 极低

外部连接机制是系统成熟后的扩展方向，Pre-Genesis 阶段完全不需要。

---

## 4. 实施建议

### 4.1 优先级排序

| 优先级 | 标准 | 时机 | 依赖 |
|:---|:---|:---|:---|
| P0 | 会话连续性标准 (SessionContinuity.md) | Pre-Genesis 阶段 | 无 |
| P1 | 记忆管理标准 (MemoryManagement.md) | Pre-Genesis 阶段 | 无 |
| P2 | 协议补全 (A/B/C 独立文件) | Phase 0-B（Board 就位后） | Task 0-A-6 |
| P3 | 价值成本账本标准 | Phase 1（正式运行后） | @CTO 就位 |
| P3 | 信任圈实施标准 | Phase 1（正式运行后） | @GM 正式运行 |
| P4 | 能力模式标准 | Phase 1+ | 模式积累 |
| P4 | 知识圈实施标准 | Phase 1+ | @Sage 就位 |
| P5 | 连接标准 | Phase 2+ | 系统成熟 |

### 4.2 Pre-Genesis 阶段的最小标准集

```
Standards/
├── README.md                    ← 标准总索引 (已有)
├── SoulInterface.md             ← 角色接口标准 (已有, v1.0)
├── SessionContinuity.md         ← 会话连续性标准 (待创建)
└── MemoryManagement.md          ← 记忆管理标准 (待创建)
```

只需要新增 2 个标准文件。其他机制要么已嵌入 Soul Interface，要么可以延后到系统正式运行后。

### 4.3 "提前订好" vs "后面再搞" 的判断原则

| 判断维度 | 提前订好 | 后面再搞 |
|:---|:---|:---|
| Pre-Genesis 是否在用？ | ✅ 已经在用 → 标准化 | ❌ 还没用 → 延后 |
| 不标准化的代价？ | 高（混乱、不一致） → 标准化 | 低（影响小） → 延后 |
| 标准是否会频繁变更？ | 稳定 → 标准化 | 不确定 → 延后 |
| 依赖的角色是否就位？ | 已就位 → 标准化 | 未就位 → 延后 |

---

## 5. 总结

1. **目录结构**：保持当前扁平结构，不做大重组。收益不足以覆盖成本。
2. **标准体系**：当前只需新增 2 个标准（会话连续性 + 记忆管理），其他延后。
3. **核心原则**：最小可用标准 + 渐进扩展。Pre-Genesis 阶段的重点是推进创世协议，不是完善标准体系。
4. **协议补全**：等 Board 就位后再做，Pre-Genesis 阶段没有正式的协议执行环境。

---

## 修改日志

| 日期 | 版本 | 修改内容 | 作者 |
|:---|:---|:---|:---|
| 2026-02-12 | v1.0 | 初始版本 | @Worker-Kiro |

---

*报告生成时间: 2026-02-12*
*分析工具: Kiro IDE + SharedBrain RFC 深度分析*
