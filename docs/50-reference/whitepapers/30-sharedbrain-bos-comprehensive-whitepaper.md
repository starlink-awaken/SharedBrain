---
Type: LeafNavigator
Status: ACTIVE
Version: 1.2.0
Owner: '@Prime'
Updated: '2026-05-16'
Authority: docs/AGENTS.md
Layer: L3
Domain: docs/reference/whitepapers
Summary: SharedBrain B-OS 中文综合白皮书（研究报告体），整合愿景、产品、场景、架构、接口、运维、治理与规范来源。
Tags:
  - whitepaper
  - product
  - architecture
  - operations
  - governance
  - research-report
---

# SharedBrain B-OS 综合白皮书

> **中文版 / Research Report Edition**  
> **主题**：从愿景目标到产品能力、业务流程、系统架构、数据与信息架构、部署、接口、治理与运维的一体化全景说明  
> **适用对象**：管理者、产品负责人、架构师、开发者、运维人员、治理负责人、生态合作方  
> **文档定位**：整合与路由，不替代实现级 SSOT

---

## 🗺️ 位置与职责

本页是 SharedBrain 的综合白皮书叶子页，用于把产品、架构、运维和治理信息整合为单份高密度对外/对内说明文档。

## 📁 路由表

| Route | Purpose | When to use |
|---|---|---|
| `30-sharedbrain-bos-comprehensive-whitepaper.md` | 综合白皮书正文 | 需要一份全景说明时 |
| `../../README.md` | 文档总入口 | 需要回到分角色导航时 |
| `../../20-architecture/README.md` | 架构钻取入口 | 需要看架构细节时 |
| `../../03-operations/README.md` | 运维钻取入口 | 需要看 operator 细节时 |
| `../../04-releases/README.md` | 治理真值入口 | 需要看 truth artifacts 时 |

## 零、执行摘要

### 0.1 报告结论

SharedBrain B-OS 当前已经不是“若干 AI 能力的松散集合”，而是一个**具备明确 runtime 主链、严格架构边界、初步治理体系与持续扩展方向**的 AI Operating System。

项目最重要的主链是：

> **CLI → daemon / control plane → BOS-URI routing → execution / swarm / workers**

围绕这条主链，SharedBrain 正在把任务执行、知识沉淀、观测运维、治理审批和生态扩展逐步收敛进同一个可持续运行框架中。

### 0.2 核心判断

| 评估维度 | 当前判断 | 结论 |
|---|---|---|
| 产品主线 | 已经清晰 | 以 runtime 主链为核心，不再是分散功能展示 |
| 架构骨架 | 已经形成 | 分层架构与域边界是当前最稳定资产之一 |
| 知识沉淀能力 | 已具价值 | memory / harvest / knowledge integration 已形成复用闭环 |
| 治理能力 | 已有基础 | approval、release truth、质量门禁开始形成可信边界 |
| 生态产品化 | 增长面，有治理边界 | plugin / MCP / federation 是受控增长路径，具备最小支持旅程、失败关闭合约和 operator 判断依据；它们不是 runtime core，不替代主链 |
| 连续性与观测 | 属于增长带 | continuity 与 richer observability 仍需持续打磨 |

### 0.3 关键发现

1. **主链比外围更成熟**：CLI、daemon、路由、执行链路是项目的事实主战场。
2. **知识与治理是差异化能力**：SharedBrain 的价值不止于“执行”，还在于“沉淀”和“可控”。
3. **文档与历史面很大**：需要持续做信息收敛，否则会影响理解成本和产品表达。
4. **增长带与核心带需要持续分层**：联邦、插件、MCP、连续性和 richer observability 需要发展，但不能稀释主链。plugin / MCP / federation 是生态增长路径，各有明确最小支持旅程、失败关闭合约和运维回滚路径；它们始终需要声明回退到 runtime core 主链的路径。

### 0.4 建议阅读顺序

1. 决策者优先看：**一页读懂 SharedBrain**、**愿景、使命与战略目标**、**应用场景、用户旅程与产品价值**。
2. 架构与研发优先看：**功能架构与能力成熟度**、**系统架构**、**技术模块地图**、**接口与 API 版图**。
3. 运维与治理优先看：**业务流程与运行闭环**、**部署与运行架构**、**用户、帮助、运维与治理体系**。
4. 需要钻取真相源时，直接看：**案例、FAQ 与规范来源映射**。

---

## 阅读导航

本白皮书面向**业务、技术、用户、运维与治理**五类视角，采用“研究报告体”组织方式：先给结论，再展开结构，最后提供来源映射与落地建议。

如果你希望一页掌握项目，请重点阅读以下三段：

- SharedBrain 到底是什么；
- 它现在最有价值的场景与能力；
- 它为什么能在自治与治理之间保持平衡。

---

## 一、一页读懂 SharedBrain

### 1.1 项目定义

**SharedBrain B-OS** 是一个采用“器官域 + 微内核 + 治理约束”模型构建的 AI Operating System。  
它试图把原本碎片化的 AI 能力——包括任务执行、知识沉淀、治理审批、观测运维和生态扩展——收敛到同一套运行时框架中。

这意味着 SharedBrain 不是单一 Agent，也不是单纯的脚本集合，而是一个具备以下特征的系统：

- 有稳定入口；
- 有统一路由；
- 有状态与记忆；
- 有治理边界；
- 有持续扩展能力。

### 1.2 一页摘要

| 维度 | 摘要 |
|---|---|
| 项目定位 | 面向 AI 原生工作流的运行时系统、控制面和知识沉淀底座 |
| 核心价值 | 持续性、可治理性、可观测性、可扩展性 |
| 主产品主线 | CLI/daemon/runtime 主链 |
| 关键差异点 | 不止执行任务，还沉淀知识、保留治理、支持生态扩展 |
| 当前强项 | 任务编排、域路由、知识沉淀、治理纪律、架构约束 |
| 主要增长带 | 联邦、插件、连续性、对外产品化表达、 richer observability |

### 1.3 一页架构总图

```text
+---------------------------+
| User / CLI / API / Tools  |
+-------------+-------------+
              |
              v
+---------------------------+
| daemon / control plane    |
+-------------+-------------+
              |
              v
+---------------------------+
| BOS-URI routing layer     |
+------+------+------+------+
       |      |      |      |
       v      v      v      v
  +---------+ +---------+ +---------+ +-----------+
  |Execution| | Memory  | |Govern.  | |Monitoring |
  | /Swarm  | | /Knowl. | | /Approval| | /Pulse   |
  +----+----+ +----+----+ +----+----+ +-----+-----+
       |           |           |            |
       +-----------+-----------+------------+
                           |
                           v
                 +-------------------+
                 | Ecosystem Growth  |
                 | Plugin / MCP /    |
                 | Federation        |
                 +-------------------+
```

### 1.4 为什么它重要

传统 AI 工具往往面临四类问题：

1. 一次性：任务结束即上下文丢失；
2. 无治理：高风险动作没有边界；
3. 不可追踪：很难知道系统如何得出结果；
4. 难复用：结果无法沉淀为后续能力。

SharedBrain 的目标，是把这些问题收敛为系统层能力，而不是靠临时流程和人工约定去兜底。

---

## 二、愿景、使命与战略目标

### 2.1 愿景

SharedBrain 的长期愿景，是把“AI 助手”升级为“AI 运行时系统”。  
在这个系统里，AI 不是一次性对话或某个模型 API 的包装，而是一个可持续运行、可治理、可扩展的数字基础设施。

### 2.2 使命

当前阶段的使命偏工程化与产品化落地，主要体现在四个方向：

1. 建立稳定、统一的任务运行主线；
2. 建立可追踪、可积累的知识与上下文体系；
3. 建立对高风险动作可解释、可审计、可审批的治理边界；
4. 在不破坏核心 runtime 的前提下，逐步发展生态与联邦能力。

### 2.3 战略目标

| 战略目标 | 对应含义 | 对外价值 |
|---|---|---|
| 统一运行时 | 让入口、路由、执行、状态回写保持一致 | 降低系统复杂度与学习成本 |
| 持续知识化 | 让结果进入 memory / knowledge，而不是停留在一次输出里 | 提升复用率与长期价值 |
| 治理包裹自治 | 用审批、truth、质量门禁保护自治能力 | 提升可信度与可审计性 |
| 运维可持续 | 让 pulse、health、status、恢复流程成为系统组成部分 | 降低运行风险 |
| 生态可增长 | 在受控前提下发展插件、MCP、联邦 | 打开平台能力边界 |

### 2.4 非目标与约束

为了避免误解，当前阶段也有明确非目标：

- 不把所有实验能力包装成“已经成熟的产品功能”；
- 不用生态扩展面取代核心 runtime 主链；
- 不牺牲架构边界换取短期功能堆叠；
- 不用文档堆积掩盖产品定位不清的问题。

### 2.5 战略判断

SharedBrain 当前最真实的状态是：  
**主链清晰、结构严格、增长方向明确，但生态产品化深度仍需进一步建设。**

---

## 三、应用场景、用户旅程与产品价值

### 3.1 主要应用场景

SharedBrain 适合“AI 工作需要持续存在”的场景，而不仅仅是一次问答。

| 应用场景 | 典型问题 | SharedBrain 提供的价值 |
|---|---|---|
| 首次接入与快速验证 | 如何快速完成 first success | 提供 CLI、daemon、health、task 等标准链路 |
| AI 任务编排 | 如何把模糊意图变成可追踪任务 | 通过提交、路由、执行、状态跟踪形成闭环 |
| 知识沉淀与复用 | 如何避免每次从零开始 | 将结果沉淀到 memory / harvest / knowledge integration |
| 治理与审批 | 如何让自治系统可控 | 通过 approval、release truth、质量门禁降低风险 |
| 运行监控与恢复 | 如何发现异常并恢复 | 通过 status、health、pulse、runbook 形成观测面 |
| 平台扩展与联邦 | 如何在不破坏主链下扩展 | 通过 gateway、plugin、MCP、federation 形成增长面 |

### 3.2 用户角色与旅程

| 用户角色 | 关注点 | 典型旅程 |
|---|---|---|
| 新用户 | 快速理解、快速跑通 | 安装 → 初始化 → 启动 daemon → 提交首个任务 → 看结果 |
| 开发者 | 架构边界、API、扩展点 | 阅读架构 → 接口接入 → 修改模块 → 测试与治理门禁 |
| 运维人员 | 运行状态、恢复、容量与质量 | 启动服务 → 观察 pulse / health → 执行 runbook |
| 治理负责人 | 风险边界、审批路径、发布真相 | 审核高风险动作 → 检查 truth / baseline → 放行发布 |
| 生态合作方 | 插件、MCP、联邦入口 | 查看接口与集成 → 扩展能力 → 在受控边界内接入 |

### 3.3 用户旅程图

```text
New User
  -> install / init
  -> daemon up
  -> first task
  -> observe result
  -> understand value

Developer
  -> architecture reading
  -> API / BOS-URI understanding
  -> feature or plugin integration
  -> test / quality gates
  -> governed delivery

Operator
  -> health / status / pulse
  -> issue detection
  -> runbook execution
  -> recovery / follow-up

Governance Owner
  -> review change
  -> inspect truth / baselines
  -> approval decision
  -> release confidence
```

### 3.4 产品价值主张

SharedBrain 的价值不在于“回答更多问题”，而在于：

1. **把 AI 工作变成系统性工作对象**；
2. **把 AI 结果变成可复用知识资产**；
3. **把自治行为包裹进治理与运维体系**；
4. **把平台增长控制在可演进、可审计、可恢复的边界内。**

### 3.5 场景层面的判断

从场景成熟度看，当前最强的是：

- first success 路径；
- 任务提交与执行主链；
- 知识沉淀与治理闭环。

仍需进一步产品化的，是：

- richer observability 体验；
- 联邦场景的产品包装；
- 插件与 MCP 的“开发者可上手”深度。

---

## 四、功能架构与能力成熟度

### 4.1 功能架构总览

从产品能力看，SharedBrain 可以抽象为六大功能层：

| 功能层 | 说明 | 代表入口 |
|---|---|---|
| 任务与编排 | 接收任务、分发任务、跟踪任务状态 | `bos task submit`, `bos task list`, `bos task status` |
| 路由与控制面 | 把意图和调用映射到具体域能力 | `bos call`, BOS-URI, daemon |
| 记忆与知识 | 存储结果、查询历史、沉淀知识 | `bos memory query`、memory APIs |
| 观测与运维 | 查看状态、脉冲、健康、恢复 | `bos status`, `bos health`, `bos pulse --follow` |
| 治理与审批 | 对重要或高风险动作做包裹 | `bos approval ...` |
| 生态与扩展 | 插件、扩展、MCP、联邦 | `bos plugin`, `bos ext`, gateway / federation |

### 4.2 能力成熟度地图

| 能力族 | 现状判断 | 说明 |
|---|---|---|
| CLI / daemon / routing / execution 主链 | `core` | 是当前产品与工程事实上的核心中枢 |
| Memory / Harvest / Knowledge | `mature` | 已形成持续知识化能力 |
| Immunity / Governance / Release Truth | `mature` | 治理和质量门禁开始形成体系 |
| Monitoring / Dashboard | `usable-but-narrow` | 已可用，但 richer 观测面仍需扩展 |
| Continuity / Session | `emerging` | 连续性思路清晰，产品深度仍在完善 |
| Plugin / MCP / Federation | `emerging` | 扩展方向明确；各有一条最小支持旅程、失败关闭合约与 operator 回滚路径；不作为 runtime core，不替代主链 |
| Demo / Frontend / Experimental Surface | `experimental` | 适合展示与探索，不应混同为核心稳定面 |

### 4.3 能力到用户的映射

| 用户角色 | 最核心能力 | 价值体现 |
|---|---|---|
| 新用户 | task / status / pulse | 快速看到系统真的在工作 |
| 开发者 | BOS-URI / API / plugin / MCP | 理解结构并安全扩展 |
| 运维人员 | health / pulse / monitoring / runbook | 可观测、可诊断、可恢复 |
| 治理负责人 | approval / truth / baseline | 可审核、可放行、可追责 |
| 合作方 | gateway / federation / extension | 在边界内接入生态能力 |

### 4.4 功能架构图

```text
                +----------------------+
                |  User / Operator     |
                +----------+-----------+
                           |
                           v
        +------------------------------------------+
        |          Runtime Mainline                |
        | task submit -> route -> execute -> state |
        +------------------+-----------------------+
                           |
      +--------------------+--------------------+
      |                    |                    |
      v                    v                    v
+------------+      +-------------+      +-------------+
| Memory     |      | Governance  |      | Monitoring  |
| Knowledge  |      | Approval    |      | Pulse       |
+------------+      +-------------+      +-------------+
      |                    |                    |
      +--------------------+--------------------+
                           |
                           v
               +---------------------------+
               | Ecosystem / Federation    |
               | Plugin / MCP / Gateway    |
               +---------------------------+
```

### 4.5 关键判断

项目当前最重要的产品策略，是：  
**坚持主链稳定，把增长面与实验面分层管理。**

如果把所有能力都描述成“同等成熟”，会破坏用户预期；  
如果只强调主链而不建设增长带，又会让平台失去长期演进空间。

### 4.6 生态增长面产品化边界

plugin / MCP / federation 是生态增长路径，不是 runtime core。每条增长面都具备：

- 一条明确标记的最小支持旅程（minimum supported journey）
- 失败关闭合约（fail-close contract）与 operator 回滚路径
- readiness 等级与 governance 放行门控

Production-critical 生态路由在缺少 readiness、兼容性或回滚证据时必须执行失败关闭策略。

规范包入口：`docs/03-operations/ecosystem-productization-profile.md`  
机器可读合约：`docs/04-releases/_truth/ecosystem-supported-journeys.json`、`docs/04-releases/_truth/ecosystem-fail-close-contract.json`

---

## 五、业务流程与运行闭环

### 5.1 首次成功闭环

```text
发现项目 -> 安装与初始化 -> 启动 daemon -> 提交首个任务 -> 查看 pulse / status -> 获得结果
```

这是 SharedBrain 的最小可验证价值链，也是用户是否愿意继续探索平台的关键门槛。

### 5.2 核心执行闭环

```text
用户意图 -> CLI / API 入口 -> daemon / control plane -> BOS-URI 路由 -> execution / swarm / workers -> 结果输出 -> 状态回写
```

这是整个系统最重要的业务流程，也是最需要持续保持稳定的主链。

### 5.3 知识沉淀闭环

```text
执行结果 -> memory 写入 -> harvest / knowledge integration -> 后续查询与复用
```

SharedBrain 与普通自动化脚本最大的差异之一，在于它试图让“结果”变成“资产”。

### 5.4 治理发布闭环

```text
变更提案 -> 审批 / 治理检查 -> 基线与 truth 更新 -> 测试与质量门禁 -> 部署 / 运维放行
```

这条闭环保证系统不会因为自治能力的增强而失去约束。

### 5.5 业务闭环关系图

```text
            +----------------+
            | User Intention |
            +-------+--------+
                    |
                    v
            +----------------+
            | Runtime Action |
            +-------+--------+
                    |
        +-----------+------------+
        |                        |
        v                        v
+---------------+         +---------------+
| Result Output |         | State / Event |
+-------+-------+         +-------+-------+
        |                         |
        v                         v
+---------------+         +---------------+
| Memory / Know.|         | Monitoring    |
+-------+-------+         +-------+-------+
        |                         |
        +-----------+-------------+
                    |
                    v
            +----------------+
            | Governance     |
            | Confidence     |
            +----------------+
```

### 5.6 闭环层面的主要风险

| 风险点 | 说明 | 当前应对方式 |
|---|---|---|
| 主链漂移 | 文档或入口与真实命令面不一致 | 文档质量测试、命令一致性治理 |
| 结果不可追踪 | 结果没有回写状态或事件 | status / pulse / monitoring |
| 知识断裂 | 执行结果没有沉淀 | memory / harvest / knowledge integration |
| 自治失控 | 高风险动作缺少治理 | approval / truth / baselines |

---

## 六、系统架构

### 6.1 分层架构

SharedBrain 采用严格的单向依赖箭头：

```text
organs/D-* -> nucleus/Z-Microkernel -> nucleus/Z-Core -> nucleus/Z-Spore
```

### 6.2 各层职责

| 层级 | 职责 | 说明 |
|---|---|---|
| organs / D-* | 业务能力域 | 承载执行、记忆、治理、网关、监控等具体能力 |
| Z-Microkernel | 路由与协调 | 负责 BOS-URI、调度、控制面和跨域编排 |
| Z-Core | 法律与规则层 | 约束系统行为，保护架构与治理边界 |
| Z-Spore | 种子与底层抽象 | 提供更底层的内核性能力与原型基础 |

### 6.3 系统架构图

```text
+--------------------------------------------------------------+
|                       External Surfaces                      |
| CLI | API | Daemon | Docs | Monitoring Views | Extensions    |
+-------------------------------+------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|                    nucleus/Z-Microkernel                     |
| routing | coordination | syscall seams | control plane       |
+-------------------------------+------------------------------+
                                |
        +-----------------------+-----------------------+
        |                       |                       |
        v                       v                       v
+---------------+      +----------------+      +----------------+
| organs/D-*    |      | nucleus/Z-Core |      | nucleus/Z-Spore|
| execution     |      | rules / law    |      | seed / engine  |
| memory        |      | intent         |      | archetypes     |
| gateway       |      | governance     |      | primitives     |
| monitoring    |      | constraints    |      |                |
| immunity       |      +----------------+      +----------------+
+---------------+
```

### 6.4 跨域调用原则

系统强调：

1. 业务能力优先留在器官域；
2. 跨域编排优先通过 Z-Microkernel；
3. 不允许反向依赖破坏层级箭头；
4. 高风险动作要与治理与观测面衔接。

### 6.5 架构判断

当前项目最清晰的架构特征，是**控制面与执行面已经形成骨架**。  
未来需要持续增强的，是：

- richer observability；
- continuity / session consistency；
- federation 与 plugin 的产品化深度；
- 文档与历史面的信息收敛。

---

## 七、数据架构

### 7.1 数据对象类型

| 数据对象 | 作用 | 典型消费者 |
|---|---|---|
| 任务状态数据 | 表示任务生命周期、执行状态、结果摘要 | CLI、dashboard、operators |
| 记忆与知识数据 | 表示可复用上下文、知识条目、检索结果 | runtime、memory query、knowledge flows |
| 事件与指标数据 | 支撑脉冲流、监控、健康检查、运维诊断 | monitoring、operators、automation |
| 治理与发布真相数据 | 支撑 baseline、truth、审批与质量门禁 | governance owners、CI、release |
| 配置与角色数据 | 支撑运行配置、角色、插件、策略信息 | runtime、operators、extenders |

### 7.2 数据流主线

```text
input intention -> task state -> execution output -> memory / knowledge -> event / metrics -> governance evidence
```

### 7.3 数据分层关系图

```text
+-------------------+
| Intention / Input |
+---------+---------+
          |
          v
+-------------------+
| Task State Layer  |
+----+---------+----+
     |         |
     v         v
+--------+  +--------+
| Result |  | Events |
+---+----+  +----+---+
    |            |
    v            v
+--------+  +-----------+
| Memory |  | Metrics   |
| /Knowl.|  | Monitoring|
+---+----+  +-----+-----+
    |               |
    +-------+-------+
            |
            v
     +-------------+
     | Governance  |
     | Evidence    |
     +-------------+
```

### 7.4 数据架构价值

SharedBrain 的数据架构不是为了“留档而留档”，而是为了让系统具备三种核心能力：

1. 可追踪；
2. 可复用；
3. 可审计。

### 7.5 数据层面的主要挑战

- 状态、记忆、事件、治理数据需要持续保持语义一致；
- 多个增长带扩展后，数据边界必须继续清晰；
- 文档与实现对数据结构的描述需要持续收敛。

---

## 八、信息架构

### 8.1 信息分层

项目当前的信息面较大，因此信息架构本身就很关键。

| 信息层 | 主要位置 | 作用 |
|---|---|---|
| 总览与用户资料 | `docs/00-overview/`, `docs/01-users/` | 项目介绍、入门、指南、FAQ |
| 开发与接口资料 | `docs/02-developers/`, `docs/50-reference/`, `docs/60-api/` | 架构、API、开发参考 |
| 运维与部署资料 | `docs/03-operations/`, `docs/04-deploy/` | 运行、监控、恢复、部署 |
| 发布与治理资料 | `docs/04-releases/` | 版本、truth、治理基线 |
| 过程与历史资料 | `archive/`, `reports/`, `plans/` 等 | 过程留痕、历史兼容、研究沉淀 |

### 8.2 信息架构图

```text
+-------------------------+
| Human-facing Docs       |
| overview / users / ops  |
+-----------+-------------+
            |
            v
+-------------------------+
| Technical Reference     |
| architecture / API /    |
| reference               |
+-----------+-------------+
            |
   +--------+---------+
   |                  |
   v                  v
+---------+      +-----------+
| Release |      | Process   |
| Truth   |      | /History  |
+---------+      +-----------+
```

### 8.3 信息架构原则

项目在文档治理上强调几组边界：

- 人类文档 vs 机器/治理文档
- 结果文档 vs 过程文档
- 规范文档 vs 历史兼容文档

因此，本白皮书的职责是**整合、解释、对齐与路由**，而不是“重写一切规范”。

### 8.4 信息架构判断

SharedBrain 的长期挑战之一，不是“资料不够”，而是“资料很多但需要持续收敛”。  
这也是为什么白皮书需要采用研究报告式结构：先给结论，再回指来源。

---

## 九、部署与运行架构

### 9.1 部署模式

| 部署模式 | 适用情况 | 主要特点 |
|---|---|---|
| 本地单节点 | 开发、验证、first success、单机运行 | 结构简单、反馈快、最适合理解主链 |
| 受控多节点 / 有界联邦 | 内部扩展、受控协同 | 需要更清晰的治理和运行边界 |
| 更广域联邦 | 高阶阶段 | 需要更严格的风险与 SLO 管理 |

### 9.2 运行组成

部署与运行架构通常由以下要素组成：

- CLI 入口；
- daemon / control plane；
- 各业务器官域；
- 监控与健康检查面；
- 网关与联邦面；
- 可选容器化与基础设施编排。

### 9.3 部署架构图

```text
                 +------------------+
                 | User / Operator  |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 | CLI / API Layer  |
                 +--------+---------+
                          |
                          v
                 +------------------+
                 | daemon / control |
                 | plane            |
                 +---+----------+---+
                     |          |
                     v          v
            +------------+   +-------------+
            | core organ |   | monitoring  |
            | domains    |   | / health    |
            +------+-----+   +------+------+
                   |                |
                   +--------+-------+
                            |
                            v
                    +---------------+
                    | gateway /     |
                    | federation    |
                    +---------------+
```

### 9.4 运行架构建议

当前最推荐的落地策略仍然是：

1. 先用单节点或强受控模式稳定主链；
2. 再逐步开放联邦、插件与生态能力；
3. 把每一次扩展都放进治理和运维框架里。

### 9.5 运行层面的关键观察

- 运维面已经具备基本入口，但 richer dashboard 体验仍可继续加强；
- 运行时与治理体系已经开始耦合，这是系统可信度的基础；
- 扩展到更复杂部署时，最重要的是保持主链不变形。

---

## 十、技术模块地图

### 10.1 核心业务器官域

| 模块域 | 主要职责 | 在产品中的角色 |
|---|---|---|
| D-Execution | 任务执行、工作流推进、agent orchestration | 运行时心脏 |
| D-Memory | 记忆生命周期、检索、沉淀与复用 | 知识资产中枢 |
| D-Gateway | 外部接入、网关、联邦、MCP 相关能力 | 对外扩展前门 |
| D-Governance | 规则、审批、策略与治理工作流 | 风险包裹层 |
| D-Immunity | 安全、审计、隔离、防护 | 可信运行保护层 |
| D-Monitoring | 健康、指标、可观测性、告警 | 运行反馈层 |
| D-Harvest | 信息采集、知识收集 | 输入与沉淀补给层 |
| D-KnowledgeIntegration | 语义整合、知识图谱式能力 | 知识组织层 |
| D-Economy | 资源与能量语义 | 成本与资源调度层 |
| D-Genesis | 自举、演化、生成性机制 | 生长能力层 |
| D-Logos | 文档治理、上下文校验与表达层能力 | 文档与语义约束层 |

### 10.2 内核层模块

| 模块 | 职责 | 位置 |
|---|---|---|
| Z-Microkernel | 路由、编排、控制面与 syscall seam | 中央协调层 |
| Z-Core | 规则、法律、意图与治理约束 | 行为法则层 |
| Z-Spore | 更底层的种子能力、引擎与原型抽象 | 基因与底座层 |

### 10.3 技术模块关系图

```text
                +----------------------+
                |   Z-Microkernel      |
                | routing / coord.     |
                +----------+-----------+
                           |
      +--------------------+--------------------+
      |                    |                    |
      v                    v                    v
+-------------+     +-------------+     +-------------+
| D-Execution |     | D-Memory    |     | D-Gateway   |
+------+------+     +------+------+     +------+------+
       |                   |                   |
       v                   v                   v
+-------------+     +-------------+     +-------------+
| D-Monitoring|     | D-Harvest   |     | Federation  |
+------+------+     +------+------+     +------+------+
       |                   |                   |
       +-----------+-------+---------+---------+
                   |                 |
                   v                 v
            +-------------+   +-------------+
            | D-Governance|   | D-Immunity  |
            +-------------+   +-------------+
```

### 10.4 模块地图判断

模块地图的意义，不是证明“模块很多”，而是展示：

- 业务器官域承载了产品能力；
- 微内核保证跨域协调；
- 治理与免疫层为系统提供可信边界；
- 增长带在结构上有位置，但不应压倒核心主链。

---

## 十一、接口与 API 版图

### 11.1 接口层级

| 接口层 | 作用 | 典型对象 |
|---|---|---|
| CLI 命令接口 | 人使用的直接入口 | 新用户、操作者、研发 |
| BOS-URI 合约 | 域间调用与能力寻址抽象 | 内核、器官域、运行时 |
| API / OpenAPI | 程序接入与系统对接入口 | 外部系统、开发者 |
| Plugin / Extension / MCP | 能力扩展与生态集成入口 | 扩展方、合作方 |

### 11.2 接口与 API 版图图

```text
          +------------------------+
          | Human Interfaces       |
          | CLI / docs / commands  |
          +-----------+------------+
                      |
                      v
          +------------------------+
          | System Interfaces      |
          | daemon / BOS-URI / API |
          +-----------+------------+
                      |
          +-----------+------------+
          |                        |
          v                        v
 +------------------+      +------------------+
 | Internal Domains |      | External Integr. |
 | organs / runtime |      | plugin / MCP     |
 +------------------+      +------------------+
```

### 11.3 接口设计原则

SharedBrain 的接口设计强调：

1. 用户入口可操作；
2. 系统内部可路由；
3. 外部集成可对接；
4. 扩展生态可受控。

### 11.4 接口层面的关键判断

从平台视角看，**接口与 API 版图**不是附属品，而是 SharedBrain 作为操作系统式平台的关键构成。  
但从成熟度上看，当前最稳定的仍是围绕 runtime 主链的接口面。

---

## 十二、用户、帮助、运维与治理体系

### 12.1 用户支持体系

| 视角 | 主要资料 | 作用 |
|---|---|---|
| 新用户 | `QUICKSTART.md`、入门教程、first-task 文档 | 建立 first success |
| 开发者 | 开发者文档、架构文档、API 文档 | 理解结构与扩展方式 |
| 运维人员 | operations README、runbook、monitoring、troubleshooting | 管理运行、监控与恢复 |
| 治理负责人 | release、truth、baseline、approval 工作流 | 做风险控制与发布放行 |

### 12.2 运行与治理协同图

```text
Issue / Change
   |
   v
Observe -> Diagnose -> Runbook / Fix -> Validate -> Approval -> Release Confidence
   |            |             |             |           |
   v            v             v             v           v
pulse        health       operator      tests /     truth /
status       monitoring   action        gates       baselines
```

### 12.3 运营与帮助机制

项目当前已经形成一套分层帮助体系：

1. 根入口与快速开始；
2. 用户文档与旅程路由；
3. 开发与架构资料；
4. 运维与故障处理资料；
5. 治理与发布真相资料。

### 12.4 治理体系价值

SharedBrain 之所以能承接更复杂的 AI 运行时能力，不只是因为它能“执行任务”，更因为它逐步建立了：

- 质量门禁；
- 审批入口；
- 发布真相；
- 文档规范边界；
- 架构层级纪律。

这些内容共同构成了项目的“可信运行条件”。

### 12.5 当前最需要持续强化的点

- 运维入口到 richer observability 的产品化衔接；
- 连续性与 session 体验的一致性；
- 联邦、插件、MCP 的帮助文档深度；
- 历史文档与当前规范之间的清晰边界。

---

## 十三、案例、FAQ 与规范来源映射

### 13.1 Canonical Source Map

| 主题 | Canonical route | Supporting route | Historical / process route |
|---|---|---|---|
| Product | `docs/01-users/README.md` | `QUICKSTART.md` | `docs/99-internal/`, `docs/archive/` |
| Architecture | `docs/20-architecture/README.md` | `ARCHITECTURE.md` | `docs/archive/`, `docs/99-internal/` |
| Operations | `docs/03-operations/README.md` | `docs/03-operations/runbook.md` | `docs/40-operations/`, `docs/archive/` |
| FAQ | `docs/01-users/04-faq/faq.md` | `docs/01-users/README.md` | `docs/beta/`, `docs/archive/` |
| Governance / truth | `docs/04-releases/README.md` | `docs/04-releases/_truth/` | `docs/25-implementation/`, `docs/99-internal/` |

### 13.2 Role entry mirror

- **新用户**：`QUICKSTART.md` -> `docs/01-users/README.md` -> first-task / FAQ  
  Evidence: `analysis/wave5_evidence/S01_cli_init.log`
  Proof status: available
- **开发者**：`docs/02-developers/README.md` -> `docs/20-architecture/README.md` -> API routes  
  Evidence: `analysis/wave5_evidence/S03_bos_uri_cross_domain.log`
  Proof status: available
- **运维人员**：`docs/03-operations/README.md` -> `runbook.md` / `monitoring.md`  
  Evidence: `analysis/wave5_evidence/S16_governance_observability_bridge.log`
  Proof status: available
- **治理负责人**：`docs/04-releases/README.md` -> `_truth/` artifacts -> roadmap/process context as needed  
  Evidence: `analysis/wave5_evidence/S04_governance_flow.log`, `analysis/wave5_evidence/S18_e2e_fullchain.log`
  Proof status: available

### 13.3 Truth / Process / History boundary

- **Truth / Canonical**：当前有效的人类入口与治理真值工件。
- **Process / In Flight**：规划、实施、对齐中的上下文，不是活跃 SSOT。
- **History / Compatibility**：追溯、兼容与旧入口保留，不作为当前真相源。

## ✍️ 操作规范

- 本页负责综合叙事与路由，不替代实现级 SSOT。
- 需要命令细节、治理真值或长链流程时，优先回指 canonical docs。
- 不把实验性能力描述成已默认承诺的核心能力。

## 🔗 依赖关系

- 文档总入口：`docs/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 运维入口：`docs/03-operations/README.md`
- 治理入口：`docs/04-releases/README.md`
- 上游规划：`docs/99-internal/02-plans/2026-05-16-next-phase-growth-governance-roadmap.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md
python3 -m pytest tests/unit/test_comprehensive_whitepaper_docs.py tests/unit/test_docs_role_entry_routing.py -q --tb=no
```

## 📚 文档位置

- 白皮书正文：`docs/50-reference/whitepapers/30-sharedbrain-bos-comprehensive-whitepaper.md`
- 文档总入口：`docs/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 运维入口：`docs/03-operations/README.md`
- 治理入口：`docs/04-releases/README.md`

## 🔄 如何更新本文件

- 当综合叙事引用的 canonical route 变化时更新 source map。
- 新增对外重要主题时优先补充路由和边界，不做无界扩写。
- 修改后运行结构校验和白皮书聚焦测试。

### 13.1 典型案例

| 案例 | 说明 | 主要价值 |
|---|---|---|
| 首个任务跑通 | 验证主链从提交到执行到结果回收是否完整 | 建立 first success |
| 知识复用案例 | 验证结果能否沉淀并在后续任务中被使用 | 证明长期价值 |
| 治理放行案例 | 验证审批、truth、质量门禁如何形成闭环 | 建立可信度 |
| 生态扩展案例 | 验证插件、MCP、联邦如何在受控前提下接入 | 打开平台边界 |

### 13.2 FAQ 主题

当前最常见的问题主要集中在：

- SharedBrain 到底是什么，和普通 AI 框架有什么不同？
- 如何快速启动并完成 first success？
- 架构中的 organs / microkernel / core / spore 分别代表什么？
- 怎样做接口集成、扩展接入和运维恢复？
- 为什么项目如此强调治理、文档边界和 SSOT？

### 13.3 规范来源映射

| 主题 | 规范来源 |
|---|---|
| 项目总览与入口 | `README.md` |
| 产品定位与能力全景 | `PRODUCT_ARCHITECTURE.md`, `FEATURES_OVERVIEW.md` |
| 产品能力图 | `docs/01-users/02-core-concepts/product-capability-map.md` |
| 用户旅程与故事 | `docs/01-users/03-tutorials/user-journeys-and-stories.md` |
| 用户指南与 CLI | `docs/01-users/03-guides/comprehensive-user-guide.md`, `docs/01-users/03-guides/cli-guide.md` |
| 系统架构与技术蓝图 | `docs/20-architecture/20-system-architecture.md`, `docs/20-architecture/38-technical-blueprint.md` |
| 运维与恢复 | `docs/03-operations/README.md`, `docs/03-operations/runbook.md` |
| 接口与 API 版图 | `docs/02-developers/03-api/README.md`, `docs/50-reference/50-api-reference.md`, `docs/02-developers/03-api/openapi.yaml` |
| FAQ | `docs/01-users/04-faq/faq.md` |

### 13.4 建议后续增强方向

| 方向 | 说明 |
|---|---|
| 观测能力产品化 | 从基础监控走向更易读、可决策的可观测体验 |
| 连续性能力 | 从技术能力走向稳定用户体验 |
| 联邦与插件产品化 | 从“可用”走向“可上手、可复制、可交付” |
| 文档收敛 | 继续压缩历史面与现行规范之间的认知成本 |

### 13.5 结语

SharedBrain 当前最真实的状态，不是“已经完成”，而是：

> **已经形成清晰主链、明确边界和持续增长方向的 AI Operating System。**

它的优势在于架构纪律、治理意识、知识沉淀和 runtime 主链；  
它的下一阶段挑战，在于把增长带做得更连续、更可观测、更可产品化。

而本白皮书的作用，就是把这件事讲清楚。

---

*Last Updated: 2026-05-16*
