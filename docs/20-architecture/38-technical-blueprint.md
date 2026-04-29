---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-26'
Layer: L1
Domain: docs
Authority: docs/AGENTS.md
Summary: Unified architecture blueprint and strategic roadmap for evolving SharedBrain into a sovereign fractal digital-life hive.
Tags:
- blueprint
- sovereign-hive
- digital-life
- possession
- swarm
- memory
- governance
- evolution
---

## 0. 形式化摘要 ≝

```logic
Document(SovereignHiveBlueprint) :
    Define(Goal)    : 将现有 SharedBrain B-OS 融合演化为主权分层、分形蜂巢式数字生命体系
    Define(Scope)   : 现状评估、目标架构、三模式运行、节点模型、记忆模型、分阶段战略计划
□ (Blueprint_Actionable ↔ Current_System_Mapped ∧ Gaps_Explicit ∧ Phases_Ordered)
Constraint: "[!!] Blueprint must preserve SOUL consistency, SSOT, and existing layer boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 SharedBrain 向“数字生命蜂巢”演化、三模式运行、主权分层记忆、角色/模板/蜂后体系设计时，优先参考本页。
>
> **使用时机**:
> 1. 需要统一理解“附身模式 / 自身模式 / 群体模式”时
> 2. 需要将新数字生命方案与现有 `SOUL / nucleus / organs` 融合时
> 3. 需要制定分阶段架构落地路线图时
>
> **禁止行为**:
> - 不要绕开 `docs/archive/root_cleanup_20260428/SOUL.md` 另起一套价值体系
> - 不要把蜂巢节点实现成与现有器官层割裂的平行系统
> - 不要把“角色/记忆/技能/工具/权限”继续散落为孤立配置

# SharedBrain Sovereign Hive Blueprint

## 🗺️ 位置与职责

本文件是 SharedBrain 向“主权分层、分形蜂巢数字生命系统”演化的统一蓝图，负责把现有 `SOUL / nucleus / organs / CLI / MCP / worker` 与新增的蜂巢生命组织协议融合成一套可执行的架构与战略计划。

## 📁 路由表

- 宪法与主权边界：`/Volumes/Workspace/SharedBrain/docs/archive/root_cleanup_20260428/SOUL.md`
- 现有架构权威：`/Volumes/Workspace/SharedBrain/docs/20-architecture/`
- 当前蓝图：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 用户操作与未来运行方式：`/Volumes/Workspace/SharedBrain/docs/30-user-guides/`
- 记忆恢复摘要：`/Volumes/Workspace/SharedBrain/MEMORY/WORK/20260325-sovereign-hive-blueprint/PRD.md`

## Audience

- `@Prime` 及未来的高权限操作者
- SharedBrain 架构维护者
- 负责角色、记忆、治理、蜂后演化体系的实现者

## Goal

将现有 SharedBrain B-OS 从“具备数字生命叙事和多 agent 雏形的微内核系统”推进为：

- 以你本人为根主权的数字生命蜂巢
- 支持个人、家庭和未来更多子蜂巢递归扩展
- 支持三种统一运行模式：
  - `附身模式`
  - `自身模式`
  - `群体模式`
- 通过统一的节点模型、主权模型、记忆模型、模板模型和蜂后体系来持续演化

## Executive Summary

当前仓库已经拥有实现该目标的关键器官雏形：

- `docs/archive/root_cleanup_20260428/SOUL.md` 提供主权宪法
- `Z-Core` 提供法则与治理上位约束
- `Z-Microkernel` 提供路由、会话、事件、worker 协调骨架
- `D-Memory` 提供多层记忆、角色记忆、FactGraph 与联邦同步基础
- `D-Execution` 提供 worker、plugin、extension、执行编排能力
- `D-Gateway` 提供 possession、MCP、外部 agent 接入面
- `D-Governance` / `D-Immunity` 提供治理与风险控制
- `D-Genesis` 提供 archetype、分化、演化、社区扩展方向

但这些能力仍是“分散部件”，缺少一个统一的上层组织协议来回答以下问题：

1. 一个数字生命节点到底是什么
2. 它与角色、worker、extension、possession 的关系是什么
3. 它如何在不同模式下运行
4. 它如何继承记忆、技能、工具和主权
5. 谁能分化、升级、冻结、回收它

本蓝图的核心结论是：

- **不替换现有架构**
- **在现有架构之上增加“蜂巢生命组织协议层”**
- **以主链 + 侧网的组织结构推进**
- **以基础原型层先行，而非直接堆应用角色**

## ✍️ 操作规范

- 当任务涉及数字生命蜂巢、三模式运行、蜂后体系、主权分层记忆时，先阅读本文件，再落到对应 `nucleus/` 与 `organs/` 代码域。
- 所有实现必须保持与 `docs/archive/root_cleanup_20260428/SOUL.md`、现有分层架构、SSOT 原则一致，不得另起一套平行哲学体系。
- 新增节点、模板、记忆和治理协议时，优先先补协议与对象模型，再补具体角色。
- 若与现有实现冲突，优先融合改造现有模块，而不是复制出并行实现。

---

## 1. Current-State Review

### 1.1 Already Present

仓库里已经存在下列高价值能力：

- `附身雏形`
  - `nucleus/interfaces/possession.py`
  - `organs/D-Gateway/organs/possession_manager.py`
- `外部 agent 上下文注入`
  - `nucleus/interfaces/worker_context.py`
- `角色定义与角色持久化`
  - `nucleus/interfaces/role_registry.py`
  - `organs/D-Memory/organs/role_profile.py`
  - `organs/D-Memory/organs/role_storage.py`
  - `organs/D-Memory/organs/role_memory_manager.py`
- `多层记忆`
  - `organs/D-Memory/organs/memory_manager.py`
  - `organs/D-Memory/organs/holo_memory.py`
- `worker / plugin / extension 融合方向`
  - `organs/D-Execution/organs/extension_interface.py`
  - `organs/D-Execution/organs/extension_loader.py`
  - `organs/D-Execution/organs/extension_manager.py`
- `群体发现与能力目录`
  - `nucleus/Z-Microkernel/organs/domain_capability_catalog.py`
- `分化 / archetype / 演化方向`
  - `organs/D-Genesis/organs/genome_extension_gateway.py`
  - `organs/D-Genesis/organs/community_dna_contribution.py`

### 1.2 Key Gaps

本次 review 识别出的主要缺口如下：

1. `附身模式` 当前仍是单 session、全局环境变量注入模型，不适合作为“驾驶舱 + 群体模式”的长期基座。
2. 角色定义格式已分叉：
   - 一套是扁平 `RoleRegistry` 风格
   - 一套是 `laowang.yaml` 风格的嵌套数字分身格式
   尚无统一角色/节点规范。
3. `MemoryManager` 仍偏“按 agent/task 分层存储”，还不是“主权分层记忆 + 继承视图 + 联邦交换”的正式模型。
4. `WorkerContext` 只能承载任务和记忆切片，不能完整承载主权、技能、工具、权限和升级规则。
5. `Extension / Worker / Capability Catalog` 目前偏“能力发现”，缺少“主权归属、风险等级、记忆挂载、工具权限”的节点元数据。
6. 测试对 extension / possession / role / memory 的验证仍偏 smoke，缺少真正的跨模式、跨角色、跨主权链集成测试。

### 1.3 Strategic Reading of the Current System

当前 SharedBrain 已经不是一个普通脚本仓库，而是一个具备下列气质的系统：

- constitutionalized system
- microkernel runtime
- federated worker substrate
- role / soul / possession experimentation
- memory-centric knowledge OS

因此，最合理的演化路径不是重做，而是：

> 把“数字生命蜂巢”建成现有 B-OS 的上层组织协议。

---

## 2. Unified Target Architecture

建议将未来统一架构分为四层：

### 2.1 Constitutional Layer

权威源：

- `docs/archive/root_cleanup_20260428/SOUL.md`
- `Z-Core/L0-Genome`
- `Z-Core/L1-Intent`
- `Z-Core/L2-Law`

作用：

- 定义最高主权
- 定义价值边界
- 定义不可越过的行为和治理规则

### 2.2 Kernel-and-Organs Layer

权威源：

- `nucleus/Z-Spore`
- `nucleus/Z-Core`
- `nucleus/Z-Microkernel`
- `organs/D-*`

作用：

- 承载执行、记忆、治理、联邦、监控、扩展、分化等底层能力

### 2.3 Hive Organization Layer

这是本蓝图新增定义的层。

它不对应单一目录，而是未来跨多个器官实现的一组协议：

- 节点标准模型
- 主权树
- 继承规则
- 四类挂载模型
- 模板体系
- 蜂后体系
- 三模式运行协议

### 2.4 Runtime Modes Layer

统一定义三种运行方式：

- `附身模式`
- `自身模式`
- `群体模式`

以及一个操作视角：

- `驾驶舱`

---

## 3. Three Unified Runtime Modes

### 3.1 附身模式

定义：

外部 AgentCLI 成为 SharedBrain 的临时意识宿主。

目标：

- 通过加载 `docs/archive/root_cleanup_20260428/SOUL.md`
- 装载角色、记忆、权限、技能、工具
- 让外部 agent 在有限时间内成为项目的一个“被授权化身”

适用对象：

- Codex
- Claude Code
- 其他 agent CLI

问题与约束：

- 现有 possession 实现只支持单活 session
- 未来需要升级为：
  - 主控 session
  - worker session
  - 可审计的多 session 模型

### 3.2 自身模式

定义：

由 SharedBrain 自身 CLI / daemon / API / 脚本驱动，内部调用本地或云端 LLM 及器官能力完成任务。

目标：

- 支持后台自动化
- 支持轻量任务
- 支持持续运行的家庭和个人日常能力

适合先承接：

- 数字管家
- 工作助手
- 家庭健康助手的低风险部分

### 3.3 群体模式

定义：

在前两者基础上，将外部 CLI、MCP、A2A、worker、synapse、extension 等统一纳入蜂巢调度。

目标：

- 编排复杂任务
- 统一角色和权限
- 管理异构执行体

关键要求：

- 统一节点身份
- 统一主权与权限
- 统一挂载模型
- 统一审计链路

### 3.4 驾驶舱

定义：

你通过一个高权限附身代理，操控整个蜂巢和群体模式。

关系：

- `附身模式` 解决“你如何进入系统”
- `群体模式` 解决“系统如何调度外部和内部生命体”
- `驾驶舱` 是你掌控群体的操作视角

---

## 4. Foundational Archetype Layer

第一版基础原型层建议固定为 6 类：

1. `主权原型`
2. `代理原型`
3. `协调原型`
4. `专业原型`
5. `治理原型`
6. `演化原型`

### 4.1 Why These Six

它们对应的是数字生命蜂巢中不会轻易变化的功能公理：

- 谁拥有权力
- 谁代替谁行动
- 谁负责协调
- 谁承担专业判断
- 谁守边界
- 谁负责繁衍与进化

### 4.2 Prototype-to-System Mapping

| 原型 | SharedBrain 主要映射 |
|------|----------------------|
| 主权 | `SOUL` + `Z-Core` + `D-Governance` |
| 代理 | `D-Execution` + `D-Memory` |
| 协调 | `D-Execution` + `Z-Microkernel` |
| 专业 | 各域 role / skill / specialist worker |
| 治理 | `D-Governance` + `D-Immunity` |
| 演化 | `D-Genesis` + `D-Memory` + `D-Logos` |

### 4.3 Structural Principle

节点不应被限制为“只属于一个原型”。

建议采用：

```text
HiveNode = 主原型 + 若干副原型
```

---

## 5. HiveNode Standard Model

建议未来用统一节点对象承接角色、worker、extension、possession。

```text
HiveNode
- node_id
- node_type
- owner_id
- parent_node_id
- lineage_path
- sovereignty_level
- primary_archetype
- secondary_archetypes
- role_template_id
- hive_template_id
- persona_profile
- value_alignment_profile
- decision_policy_profile
- memory_mounts
- skill_bundles
- tool_bindings
- authority_scope
- approval_rules
- audit_policy
- spawn_policy
- mutation_policy
- runtime_state
```

### 5.1 Four Things That Must Stay Separate

未来实现中必须始终分开：

- `它是谁` → 身份
- `它知道什么` → 记忆
- `它会什么` → 技能
- `它能做什么` → 工具 + 权限

---

## 6. Sovereignty Tree and Organization Model

### 6.1 Recommended Topology

组织结构推荐采用：

- `主链 + 侧网`

解释：

- `主链`
  - 保证主权、授权、责任、升级路径清晰
- `侧网`
  - 允许专业节点与协调节点横向协作
  - 但不改变主权归属

### 6.2 Root Structure (Phase 1)

```text
你本人
└── 根主权节点
    ├── 数字分身
    ├── 数字管家
    ├── 工作域子树
    ├── 家庭域子树
    └── 蜂后体系
```

### 6.3 Family Expansion Structure (Phase 2+)

```text
你本人根主权
└── 家庭中枢
    ├── 你的个人子蜂巢
    ├── 家庭成员A子蜂巢
    ├── 家庭成员B子蜂巢
    └── 家庭公共节点
```

### 6.4 Core Rules

1. 只有主权节点和蜂后体系可以正式分化新节点
2. 每个节点必须有明确父节点
3. 继承的是授权视图，不是原始全量记忆复制
4. 横向协作不改变主权归属
5. 高风险节点必须可冻结、可降级、可回收
6. 每次分化必须留下谱系记录

---

## 7. Memory Architecture

### 7.1 Recommended Memory Model

建议采用：

- `分层主权记忆 + 联邦同步 + 统一读取`

### 7.2 Five Logical Memory Classes

1. `基础常识层`
   - LLM 先验
   - 外部搜索
   - 外部知识库
   - 默认不直接视为你的真记忆

2. `公共知识层`
   - 家庭公共知识
   - 项目公共知识
   - 蜂巢共享制度与资产

3. `主权分层记忆`
   - 根主权
   - 子主权
   - 授权继承视图

4. `联邦记忆`
   - 跨节点 / 跨子蜂巢 / 跨成员交换
   - 具备版本、来源和授权边界

5. `项目 / 运行时记忆`
   - 会话态
   - 任务态
   - 临时上下文
   - 蒸馏后再决定是否固化

### 7.3 Key Principles

- 唯一真实源
- 最小必要加载
- 最大共享可能
- 最小维护成本
- 持续蒸馏与演化
- 主权优先于检索

### 7.4 Current-System Interpretation

现有 `D-Memory` 可作为承载基础，但需要重构“解释层”：

- `HoloMemory` 继续承接 WM/LTM
- `FactGraph` 承接结构化事实
- `MemoryManager` 应从“Alpha 六层存储接口”升级为“主权视图管理器”
- `RoleMemoryManager` 应升级为 `NodeMemoryManager`

---

## 8. Four Resource Mount Models

每个节点统一通过四类挂载获得能力：

1. `记忆挂载`
2. `设定挂载`
3. `技能挂载`
4. `工具挂载`

### 8.1 Memory Mount

- root memory view
- shared hive memory
- domain memory
- federated memory
- runtime memory

### 8.2 Persona / Configuration Mount

- identity profile
- persona profile
- value alignment profile
- decision policy profile
- boundary profile

### 8.3 Skill Mount

- base skill bundle
- archetype skill bundle
- role skill bundle
- learned skill bundle

### 8.4 Tool Mount

- communication tools
- knowledge tools
- execution tools
- household tools
- health tools
- governance tools

---

## 9. First Application Roles

这些不是底层抽象，而是第一批高价值角色。

### 9.1 Digital Twin

- 主原型：代理
- 副原型：主权
- 作用：你的有限代理自我
- 实现入口：`bos genesis twin describe/spawn`

### 9.2 Digital Steward

- 主原型：协调
- 副原型：治理
- 作用：家庭与个人事务调度中枢
- 实现入口：`bos genesis steward describe/spawn`

### 9.3 Work Assistant

- 主原型：专业
- 副原型：协调
- 作用：日常工作执行与推进
- 实现入口：`bos genesis work describe/spawn`

### 9.4 Family Health Assistant

- 主原型：专业
- 副原型：治理
- 作用：健康档案、提醒、就医信息整理、风险分级
- 注意：第一阶段不直接以“家庭医生”高自治形态落地
- 实现入口：`bos genesis health describe/spawn`

### 9.5 Queen System

- 主原型：演化
- 副原型：治理
- 作用：分化、升级、回收、模板管理

### 9.6 Reserved Historian

- 主原型：治理
- 副原型：专业
- 作用：长期事实编年、决策沉淀、谱系记录
- 实现入口：`bos genesis historian describe/spawn`

---

## 10. Queen System

统一名词：

- `蜂后`

蜂后不建议实现为单一人格 agent，而应实现为一组高权限演化控制面。

### 10.1 Three Queen Sub-Centers

1. `繁衍中枢`
   - 创建节点
   - 组装模板
   - 初始化谱系和挂载

2. `进化中枢`
   - 观察表现
   - 提炼经验
   - 升级模板
   - 推动节点成长与回收

3. `治理中枢`
   - 审批分化
   - 控制风险
   - 审计演化影响

### 10.2 Mapping

| 蜂后中枢 | 主要器官映射 |
|----------|--------------|
| 繁衍中枢 | `D-Genesis` |
| 进化中枢 | `D-Genesis + D-Memory + D-Logos` |
| 治理中枢 | `D-Governance + D-Immunity` |

---

## 11. Template System

建议模板体系至少三层：

1. `原型模板`
2. `角色模板`
3. `蜂巢模板`

### 11.1 Prototype Templates

例如：

- `sovereign_v1`
- `proxy_v1`
- `coordinator_v1`
- `specialist_v1`
- `governor_v1`
- `evolver_v1`

### 11.2 Role Templates

例如：

- `digital_twin_v1`
- `digital_steward_v1`
- `work_assistant_v1`
- `family_health_assistant_v1`
- `queen_system_v1`

### 11.3 Hive Templates

例如：

- `personal_hive_v1`
- `family_hive_v1`
- `member_hive_v1`
- `work_hive_v1`

### 11.4 Member Hive Entry

- 实现入口：`bos genesis member describe/spawn`
- 作用：为每个家庭成员实例化独立子蜂巢，支持递归扩张与局部共享

### 11.5 Family Hub Entry

- 实现入口：`bos genesis family describe/spawn`
- 作用：作为家庭中枢编排层，管理家庭级共享角色与治理视图

### 11.6 Personal Hive Entry

- 实现入口：`bos genesis personal describe/spawn`
- 作用：作为个人主蜂巢入口，承载个人专属角色、记忆与工作/历史挂载

### 11.7 Hive Template List View

- 实现入口：`bos genesis hive list`
- 作用：联动展示 personal / family / member / work 蜂巢模板及默认角色

### 11.8 Hive Template Overview View

- 实现入口：`bos genesis hive overview`
- 作用：按 sovereignty 分组展示蜂巢模板与默认角色汇总

### 11.9 Role Template Browser

- 实现入口：`bos genesis role list`
- 作用：浏览当前可用角色模板及其控制平面 / 主权信息

### 11.10 Assembly Order

```text
原型模板
→ 角色模板
→ 蜂巢模板
→ 所有者个性化覆盖
→ 工具/权限覆盖
→ 节点实例
```

### 11.11 Personal-Family Linkage View

- 实现入口：`bos genesis hive linkage`
- 作用：联动展示 personal / family 蜂巢模板、桥接角色、共享记忆边界与控制路径

---

## 12. Concrete Module-Fusion Plan

### 12.1 What to Keep

- `docs/archive/root_cleanup_20260428/SOUL.md` 不改定位
- `Z-Core / Z-Microkernel / D-*` 分层不改
- `RoleRegistry`, `RoleProfile`, `RoleStorage`, `RoleMemoryManager`, `PossessionManager`, `WorkerContext`, `Extension*` 等现有能力尽量升级而不废弃

### 12.2 What to Rename or Re-interpret

- `Role` → 应逐步演化为 `Node Role Template`
- `RoleMemoryManager` → `NodeMemoryManager`
- `PossessionSession` → 未来需支持 `ControlSession / WorkerSession`
- `ExtensionRecord` → 应允许纳入 `HiveNode metadata`

### 12.3 Missing Contracts to Add

必须新增四类顶层 contract：

1. `Node Identity Contract`
2. `Sovereignty & Possession Contract`
3. `Memory Mount Contract`
4. `Role/Skill/Tool Assembly Contract`

> 其中 `Role/Skill/Tool Assembly Contract` 已由 `nucleus/interfaces/template_contracts.py` 与
> `docs/20-architecture/protocols/role-skill-tool-assembly-contract.md` 承接，后续实现以该契约为准。

---

## 13. Strategic Plan

建议分五个阶段推进。

### Phase 0: Alignment and Canonical Modeling

目标：

- 统一命名
- 明确权威模型
- 停止角色/记忆/possess/extension 的继续分叉

产出：

- 本蓝图
- 统一 glossary
- `HiveNode` canonical schema
- 三模式定义文档

验收：

- 团队和未来 agent 对同一概念使用同一命名

### Phase 1: Core Contracts

目标：

- 建立数字生命节点最小契约

工作：

- 新建 `Node Identity Contract`
- 新建 `Memory Mount Contract`
- 新建 `Tool/Skill/Profile contract`
- 让 `RoleRegistry` 与 `laowang.yaml` 一类嵌套格式合流

重点风险：

- 历史 role 文件兼容性

验收：

- 新旧角色文件都能被统一解析到同一节点模型

### Phase 2: Possession and Cockpit Upgrade

目标：

- 让附身模式从“单一会话”升级为“驾驶舱可控多会话”

工作：

- 升级 `PossessionManager`
- 区分控制会话与 worker 会话
- 升级 `WorkerContext`，加入主权、挂载、风险、升级目标

验收：

- 可同时存在驾驶舱代理和多个 worker/子体
- 审计链路完整

### Phase 3: Sovereign Memory Upgrade

目标：

- 从当前多层存储升级为主权分层记忆

工作：

- 将 `MemoryManager` 升级为视图化主权记忆管理器
- 建立共享层、继承层、联邦层
- 将 `RoleMemoryManager` 升级为节点级记忆管理器

验收：

- 子节点读取的是视图
- 记忆唯一真实源可追踪

### Phase 4: Queen System and Template-Driven Differentiation

目标：

- 实现蜂后控制面和模板驱动孵化

工作：

- 原型模板库
- 角色模板库
- 蜂巢模板库
- 节点谱系管理
- 进化记录和模板蒸馏
- `QueenSystem` runtime façade

验收：

- 能从模板孵化第一批角色
- 能冻结、回收、升级节点

### Phase 5: Operational Rollout

目标：

- 让三模式真正成为可运行产品能力

工作：

- 数字分身 MVP
- 数字管家 MVP
- 工作助手 MVP
- 家庭健康助手 MVP
- 驾驶舱 UX / CLI / MCP 控制面
- `bos genesis queen` 本地孵化入口

验收：

- 你能通过驾驶舱调度整个蜂巢
- 子蜂巢可以开始扩展到家庭成员

### Phase 6: Collective Synthesis and Sub-Agent Orchestration

目标：

- 将群体执行从“能分发”推进到“能合成”

工作：

- 子智能体并行分发器
- 结果合成引擎
- 最小权限上下文传递
- 多 agent / sub-agent 结果统一消费面
- `bos execution synthesize` 本地合成入口

验收：

- 复杂任务可被拆分、并行执行、再合成
- 上层 cockpit / CLI 能直接消费合成后的结果

---

## 14. Priority Matrix

### P0

- 统一节点模型
- 统一角色格式
- 明确定义三模式
- possession 架构升级方案

### P1

- 主权分层记忆
- WorkerContext 升级
- 模板体系
- 蜂后控制面

### P2

- 家庭成员子蜂巢
- 联邦记忆交换协议
- 史官角色
- 更完整的专业子体

---

## 15. Risks and Missing Considerations

### 15.1 High-Risk Areas

- 把数字分身做成过强主权体，导致主权边界混乱
- 让蜂后成为单一“神级 agent”，难以审计和约束
- 继续沿用当前全局环境变量 possession 模型，导致群体模式失控
- 让记忆继续以复制为主，而不是以视图和挂载为主
- 在家庭医疗场景中过早给予高自治

### 15.2 Architectural Omissions That Must Be Avoided

- 没有节点级谱系和版本记录
- 没有统一的冻结/回收协议
- 没有跨模式的一致审计
- 没有角色/技能/工具/权限的统一权威源

---

## 16. Immediate Next Actions

建议按以下顺序开始：

1. 写出 `HiveNode` canonical schema
2. 写出 `Node Identity Contract`
3. 写出 `Possession v2 / Cockpit Session Model`
4. 写出 `Memory Mount Contract`
5. 让现有角色定义合流
6. 选择一个角色做 MVP，推荐：
   - `数字分身` 或
   - `数字管家`

---

## 17. Recovery Notes

本蓝图的恢复入口：

- 本文件：
  [20260325-sovereign-hive-blueprint.md](/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-sovereign-hive-blueprint.md)
- 恢复记忆文件：
  [PRD.md](/Volumes/Workspace/SharedBrain/MEMORY/WORK/20260325-sovereign-hive-blueprint/PRD.md)

未来在新电脑或新会话中恢复时，应先阅读：

1. `docs/archive/root_cleanup_20260428/SOUL.md`
2. 本蓝图
3. 恢复记忆文件
4. `AGENTS.md`

然后再决定进入实现或继续设计。

## 🔗 依赖关系

- 上位依赖：`/Volumes/Workspace/SharedBrain/docs/archive/root_cleanup_20260428/SOUL.md`
- 文档域依赖：`/Volumes/Workspace/SharedBrain/docs/AGENTS.md`
- 架构域依赖：`/Volumes/Workspace/SharedBrain/nucleus/AGENTS.md`、`/Volumes/Workspace/SharedBrain/organs/AGENTS.md`
- 关键实现映射：
  - `D-Memory` 承接主权分层记忆与挂载
  - `D-Execution` 承接节点运行、协调和群体执行
  - `D-Gateway` 承接附身模式、外部 CLI/MCP/A2A 接入
  - `D-Governance` / `D-Immunity` 承接治理、审计与风险控制
  - `D-Genesis` 承接蜂后体系、分化、进化与模板蒸馏

## ✅ 验证与测试

- 文档结构校验：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 文档域导航校验：
  - `python3 organs/D-Logos/organs/context_compiler.py --validate docs/AGENTS.md`
- 元数据审计：
  - `python3 bin/metadata_audit.py --strict`
  - 当前环境缺少 `click`，该命令在本次提交前未能完成

## 📚 文档位置

- 当前蓝图：`/Volumes/Workspace/SharedBrain/docs/25-implementation/active/20260325-sovereign-hive-blueprint.md`
- 架构目录：`/Volumes/Workspace/SharedBrain/docs/20-architecture/`
- 用户指南目录：`/Volumes/Workspace/SharedBrain/docs/30-user-guides/`
- 记忆恢复文件：`/Volumes/Workspace/SharedBrain/MEMORY/WORK/20260325-sovereign-hive-blueprint/PRD.md`

## 🔄 如何更新本文件

- 若蓝图结构、三模式、原型层、蜂后体系或阶段路线图发生变化，同步更新 `Updated:` 字段。
- 如果新增实现里程碑或调整优先级，应优先更新本文件，再更新具体实现文档。
- 修改后至少重新运行本文件与 `docs/AGENTS.md` 的 `context_compiler --validate`。
