---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain Hive Sovereignty Blueprint Design

**Goal:** 在现有 SharedBrain B-OS 架构之上，建立一套兼容当前实现、可持续迭代、可商业化运营的“蜂巢数字生命协议”，统一主权、角色、附身、群体协作、记忆挂载与治理机制。

**Status:** Draft Approved for Program Execution  
**Date:** 2026-03-25  
**Audience:** Prime、架构负责人、域负责人、Track Owner、治理与运维负责人

---

## 1. 执行摘要

本蓝图采用“双轨方案”：

- 兼容轨：不推翻现有 `docs/archive/root_cleanup_20260428/SOUL.md`、`nucleus/`、`organs/D-*`、`Role/Worker/Swarm/EventBus` 实现，优先建立统一解释框架和稳定演进路径。
- 终局轨：定义未来标准对象模型，包括 `HiveNode`、`SovereigntyTree`、`AssemblyTemplate`、`MountSet`、`RunModeBinding`、`LineageRecord`、`GovernanceEnvelope`。

蓝图目标不是新造一套平行系统，而是把当前已经存在但分散的能力，收束成一套：

- 主权清晰
- 模式统一
- 挂载可组合
- 风险可治理
- 演化可追踪
- 文档和实施可持续迭代

---

## 2. 当前实现复评

### 2.1 已存在的可用骨架

当前仓库已经具备承接蜂巢数字生命协议的基础设施条件：

- 宪法层：
  - `docs/archive/root_cleanup_20260428/SOUL.md` 已明确主权、人格一致性、分布式生命、资源法则、审美法则。
- 需求层：
  - `docs/10-strategy/11-product-requirements.md` 已明示附身模式、蜂群任务模式、MCP、角色、记忆、能量、审计。
- 身份与附身：
  - `nucleus/interfaces/possession.py`
  - `organs/D-Gateway/organs/possession_manager.py`
- 群体执行：
  - `nucleus/interfaces/worker_context.py`
  - `organs/D-Execution/organs/engine/hatcher.py`
- 群体注册与能力发现：
  - `organs/D-Execution/organs/extension_interface.py`
  - `organs/D-Execution/organs/extension_manager.py`
  - `nucleus/Z-Microkernel/organs/domain_capability_catalog.py`
- 运行时解耦：
  - `nucleus/Z-Microkernel/organs/event_bus.py`
- 记忆与知识闭环：
  - `organs/D-Memory/organs/memory_manager.py`
  - `organs/D-Memory/organs/role_memory_manager.py`
  - `organs/D_KnowledgeIntegration/services/context_injector.py`
  - `organs/D-Excretion/organs/memory_excretion_bridge.py`
- 数字分身角色雏形：
  - `config/roles/laowang.yaml`

### 2.2 关键差距

当前系统最大的缺口不是“少几个模块”，而是缺统一对象模型与治理语言：

1. `role / possession / worker / extension / memory` 仍是并列对象，不是一条主权链上的统一投影。
2. 三种运行模式已经有实现骨架，但还不是统一协议。
3. 记忆、设定、技能、工具已经散落存在，但还未形成正式挂载协议。
4. 现有实现计划很多，但还没有统一到一套企业级项目治理与 phase gate 机制。
5. 数字生命节点、蜂巢模板、谱系、冻结回收、驾驶舱模式等概念尚未成为权威架构对象。

---

## 3. 双轨总体架构

### 3.1 兼容轨

兼容轨的目标是：在不破坏现有 B-OS 世界观和运行链路的前提下，建立新的上层组织协议。

核心原则：

- 不替换 `docs/archive/root_cleanup_20260428/SOUL.md`，而是以上层协议继承其权威。
- 不重写 `D-*` 器官，而是对器官职责做新的统一映射。
- 不推倒现有 `role-worker-swarm-eventbus`，而是赋予其统一对象语义。
- 不把愿景能力直接表述成默认可用能力，保留“现状”和“终局”边界。

### 3.2 终局轨

终局轨的目标是：形成未来 12-18 个月的稳定目标模型。

终局对象：

- `HiveNode`
- `SovereigntyTree`
- `AssemblyTemplate`
- `MountSet`
- `RunModeBinding`
- `LineageRecord`
- `GovernanceEnvelope`
- `QueenProtocol`

### 3.3 四层统一架构

1. `Constitution Layer`
   - 权威源：`docs/archive/root_cleanup_20260428/SOUL.md`
   - 负责主权、公理、边界、物理法则、人格一致性

2. `Kernel & Organs Layer`
   - 权威源：`nucleus/`、`organs/`
   - 负责路由、执行、记忆、网关、治理、安全、排泄、监控、创世

3. `Hive Organization Protocol Layer`
   - 本蓝图新增的上位协议层
   - 负责节点、主权树、挂载、模板、谱系、冻结回收、蜂后演化

4. `Run Mode Layer`
   - 统一附身模式、自身模式、群体模式
   - 驾驶舱模式定义为：Prime 通过附身模式操作群体模式的主控视角

---

## 4. 三模式统一协议

### 4.1 附身模式

定义：外部高能力 AgentCLI 成为当前会话的意识宿主。

现状映射：

- `PossessionSession`
- `PossessionManager`
- `BOS_ROLE_ID`
- `BOS_ROLE_CONTEXT`

升级方向：

- 从“单会话环境变量注入”升级为“受治理的 Possession Binding”
- 支持驾驶舱场景下的主控会话和被控群体协作边界
- 附身对象从“角色配置”升级为“主权节点实例”

### 4.2 自身模式

定义：系统自身作为宿主，内置或外接 LLM 为认知内核，命令行、脚本、daemon、API 共同驱动运行。

现状映射：

- CLI
- daemon
- API
- 本地/云端 LLM 集成

升级方向：

- 明确哪些节点可常驻
- 明确自身模式下的默认主权边界和资源预算
- 统一和附身模式共享同一套节点装配协议

### 4.3 群体模式

定义：系统将外部 CLI、MCP、A2A、worker、synapse 实体纳入可治理的群体编排面。

现状映射：

- `WorkerContext`
- `Hatcher`
- `UnifiedExtension`
- `ExtensionManager`
- `DomainCapabilityCatalog`
- `EventBus`

升级方向：

- worker 从“任务执行体”升级为“有主权边界的运行时节点”
- 补齐主权、工具权限、技能挂载、风险等级、升级目标
- 群体协作走统一治理 envelope

### 4.4 驾驶舱模式

定义：Prime 通过附身模式进入系统，再以高权限控制面驾驭群体模式。

要求：

- 必须具备高优先级冻结权
- 必须具备跨群体观测视角
- 必须保留人工确认与仲裁机制
- 必须有完整审计轨迹

---

## 5. 主权树与节点模型

### 5.1 主权树

建议第一版主权树：

- Prime 根主权
  - 数字分身
  - 数字管家
  - 工作域子树
  - 家庭域子树
  - 蜂后体系

家庭扩展模式：

- Prime 根主权
  - 家庭中枢
    - Prime 个人子蜂巢
    - 家庭成员 A 子蜂巢
    - 家庭成员 B 子蜂巢
    - 家庭公共节点

### 5.2 节点对象

终局统一对象 `HiveNode` 建议字段：

- `node_id`
- `node_type`
- `owner_id`
- `parent_node_id`
- `sovereignty_level`
- `run_modes_supported`
- `assembly_template_id`
- `mount_set_id`
- `risk_tier`
- `status`
- `governance_policy_id`
- `lineage_id`

### 5.3 六条分化规则

1. 只有主权节点和蜂后体系能分化新节点  
2. 每个新节点必须有明确父节点  
3. 继承的是授权视图，不是原始全量记忆  
4. 横向协作不改变主权归属  
5. 高风险节点必须可冻结、可降级、可回收  
6. 任何分化都必须留下谱系记录  

---

## 6. 四类挂载模型

节点本身应最小化，能力来自挂载。

### 6.1 记忆挂载

- `root_memory_mount`
- `shared_memory_mount`
- `domain_memory_mount`
- `federated_memory_mount`
- `runtime_memory_mount`

原则：

- 默认挂视图，不挂全量原始库
- 默认按需加载
- 默认公共优先、私有谨慎

### 6.2 设定挂载

- `identity_profile`
- `persona_profile`
- `value_alignment_profile`
- `decision_policy_profile`
- `boundary_profile`

原则：

- 设定尽量结构化
- Prompt 只是设定投影，不是唯一真实源

### 6.3 技能挂载

- `base_skill_bundle`
- `archetype_skill_bundle`
- `role_skill_bundle`
- `learned_skill_bundle`

### 6.4 工具挂载

- `communication_tools`
- `knowledge_tools`
- `execution_tools`
- `household_tools`
- `health_tools`
- `governance_tools`

原则：

- 工具通过挂载授权，不直接等于角色固有属性
- 高风险工具必须受治理层审批

---

## 7. 模板体系

### 7.1 原型模板

定义基础生命公理：

- 职责
- 必备能力
- 禁止事项
- 默认治理规则
- 默认技能/工具边界
- 默认记忆挂载策略

示例：

- `agent_proxy_v1`
- `coordinator_v1`
- `specialist_v1`
- `governor_v1`
- `evolver_v1`
- `sovereign_v1`

### 7.2 角色模板

把原型组合成具体角色。

示例：

- `digital_twin_v1`
- `household_steward_v1`
- `work_assistant_v1`
- `family_health_assistant_v1`
- `queen_evolver_v1`

### 7.3 蜂巢模板

定义子蜂巢结构，而非单节点。

示例：

- `personal_hive_v1`
- `family_hive_v1`
- `member_hive_v1`
- `work_hive_v1`

### 7.4 统一装配流程

固定装配顺序：

1. 选择原型模板
2. 选择角色模板
3. 选择蜂巢模板
4. 应用个性化覆盖
5. 应用当前阶段权限覆盖
6. 挂载四类资源
7. 注入治理规则
8. 生成节点实例

---

## 8. 现状模块映射

### 8.1 已有模块如何纳入新蓝图

- `RoleRegistry / RoleProfile / config/roles/*.yaml`
  - 现阶段视为 `AssemblyTemplate + PersonaMount` 的前身

- `PossessionSession / PossessionManager`
  - 现阶段视为 `RunModeBinding(Possession)` 的前身

- `WorkerContext / Hatcher / Swarm`
  - 现阶段视为 `RunModeBinding(Collective)` 的前身

- `MemoryManager / RoleMemoryManager / HoloMemory / ContextInjector`
  - 现阶段视为 `MemoryMount + RuntimeInjection` 的前身

- `UnifiedExtension / ExtensionManager / DomainCapabilityCatalog`
  - 现阶段视为 `SkillMount + ToolMount + Discovery Registry` 的前身

- `EventBus / MemoryExcretionBridge`
  - 现阶段视为 `Lifecycle Eventing + Evolution Feedback Loop` 的前身

### 8.2 主要重构方向

第一阶段不大动器官，只做以下收束：

- 统一名词
- 明确权威源
- 把散落对象映射到目标对象模型
- 给现有运行面加上治理边界

---

## 9. 商业化大型项目迭代机制

后续项目必须按固定机制迭代，不再靠临时口头共识推进。

### 9.1 四层文档治理

1. `Constitution`
   - `docs/archive/root_cleanup_20260428/SOUL.md`
   - 回答系统为何存在、什么不能违背

2. `Strategy`
   - PRD、Roadmap、Program 定义
   - 回答做什么、为什么做、对谁有价值

3. `Blueprint`
   - 本蓝图及后续协议文档
   - 回答系统应长成什么样

4. `Implementation Track`
   - active program / milestone / plan / execution log
   - 回答当前阶段具体怎么落地

### 9.2 三类变更入口

- `RFC`
  - 跨域协议与架构变更
- `ADR`
  - 局部关键技术决策
- `Track Plan`
  - 实施阶段任务分解与交付节奏

### 9.3 五道阶段门禁

每个 Program / Phase 都必须通过：

1. `Blueprint Gate`
2. `Architecture Review Gate`
3. `Implementation Readiness Gate`
4. `Verification Gate`
5. `Operational Readiness Gate`

### 9.4 职责矩阵

- `Prime / Product Sovereign`
  - 定义目标、主权边界、最终裁决

- `Chief Architect`
  - 维护蓝图、对象模型、跨域规则

- `Track Owner`
  - 单 Program / Phase 端到端推进

- `Domain Owner`
  - 维护单域边界与实现一致性

- `Governance Owner`
  - 风险分级、权限、审计、冻结回收

- `Operations Owner`
  - 运行、发布、回滚、可观测性

- `Documentation Steward`
  - 文档权威源、一致性、追溯性

### 9.5 例会与评审节奏

- 周节奏：
  - Track Sync
  - 风险与阻塞清单

- 双周节奏：
  - Architecture Review
  - Governance Review

- 月节奏：
  - Program Review
  - Blueprint / Roadmap 校准

- 季度节奏：
  - North-Star 架构复盘
  - Compatibility Track 收口检查

---

## 10. 战略 Program 设计

### Program A — Identity & Sovereignty

目标：统一角色、附身、worker 身份与主权链。

关键交付：

- `Node Identity Contract`
- `Sovereignty Contract`
- `Possession Contract v2`
- `Cockpit Mode Spec`

### Program B — Mount & Memory

目标：形成正式的挂载协议和主权记忆视图。

关键交付：

- `Memory Mount Contract`
- `Persona Mount Contract`
- `Skill / Tool Mount Contract`
- `Memory View & Federated Memory Spec`

### Program C — Collective Runtime

目标：把群体协作从执行框架升级为可治理的群体运行面。

关键交付：

- `Collective Runtime Contract`
- `Worker Assembly Contract`
- `External Agent Onboarding Contract`
- `Governance Envelope for Workers`

### Program D — Evolution & Governance

目标：建立蜂后协议、谱系、冻结回收、演化管理与运营机制。

关键交付：

- `Lineage Protocol`
- `Queen Protocol`
- `Freeze / Downgrade / Reclaim SOP`
- `Release Governance Model`

---

## 11. 12 周落地策略

### Phase 1（Week 1-3）：定义期

- 冻结蓝图术语
- 补齐核心 contracts
- 建立文档和评审流程
- 明确当前实现与目标模型的映射表

### Phase 2（Week 4-6）：收束期

- 统一 role / possession / worker 语义
- 给 WorkerContext 增加治理字段设计
- 形成挂载协议草案
- 给 extension/capability 增加主权与风险元数据方案

### Phase 3（Week 7-9）：编排期

- 定义 collective runtime
- 明确 cockpit mode
- 建立节点装配流程
- 建立 lineage 与 audit 接口

### Phase 4（Week 10-12）：治理期

- 冻结/降级/回收机制落地
- 发布 readiness 机制
- 统一监控、风险、审计与运维手册
- 完成第一轮 program 复盘

---

## 12. 成功标准

本蓝图落地成功的判断标准不是“又多了几个 agent”，而是：

1. 项目内部对“角色、附身、worker、数字分身、蜂巢、主权、挂载、模板”拥有统一术语。
2. 任何一个运行节点都能被映射到明确主权链和治理策略。
3. 三种运行模式共享同一套生命组织协议，而不是三套平行系统。
4. 架构、实现、运营、文档形成持续稳定的企业级迭代闭环。
5. 项目换人、换机器、换会话后，仍然可以低成本恢复上下文并继续推进。

---

## 13. 非目标

以下内容不在本蓝图第一阶段直接承诺范围内：

- 立刻重写全部角色与 worker 实现
- 立刻把所有 memory 实现迁移到联邦视图模型
- 立刻支持任意数量的并发附身代理
- 立刻把家庭蜂巢全部产品化上线

第一阶段目标是统一协议、收束语言、建立治理框架、给演进留出稳定轨道。

---

## 14. 决策记录

- 决策 1：采用双轨蓝图，而不是纯兼容或纯终局。
- 决策 2：蜂巢数字生命协议是现有 B-OS 的上层组织协议，不替换底层器官架构。
- 决策 3：三模式统一于同一套生命协议，驾驶舱模式作为 Prime 的控制视角。
- 决策 4：后续迭代必须引入商业化大型项目机制，包括职责矩阵、phase gate、文档分层、RFC/ADR/Track Plan 流程。

