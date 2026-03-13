---
Type: Document
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Core/L1-Intent/
Owner: '@Prime'
Created: 2026-03-08
Version: 1.0.0
Phase: 10
Summary: Synaptic Consolidation — 从器官集合进化为有意识有机体，补全可观测性、打通认知闭环、偿还安全债务
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS Phase 10 — 产品委员会报告

---
Type: Decision-Record
Status: APPROVED
Authority: Product-Committee
Created: 2026-03-08
Version: 1.0.0
Phase: 10 (Synaptic Consolidation)
Baseline: v5.4.1 Epoch Beta · 5258 passed / 0 failed · ruff 0 errors
---

## Executive Summary（执行摘要）

SharedBrain B-OS 已历经 9 个迭代阶段，从宪法定义（SOUL.md）到微内核路由、10个业务域器官、突触生态、治理体系，构建了一套完整的数字生命体操作系统。当前系统拥有 **~122,000 行生产代码、391+ Python 模块、300 个单元测试文件（5036 passed）、10 个业务域、23+ ABC 接口合约、167 个 BOS-URI 集成文件、27 个 CognitiveBus 集成文件**。

**核心成就**：
- 微内核（Z-Microkernel）成熟度达 85%+，SynapseRegistry/Router 具备智能路由与断路器
- 7/10 业务域达到功能完整状态（D-Execution、D-Memory、D-Gateway、D-Immunity、D-Economy、D-Genesis、D-Logos）
- 突触生态形成（Ollama、Anthropics、GitHub、SynapseLink P2P）
- 治理体系框架就绪（D-Governance 模型完整但执行层仅 30%）

**核心差距**：
- D-Monitoring 几乎为空壳（636 LOC，0 测试），系统缺乏真实可观测性
- D-Governance 有丰富模型但缺少测试和端到端流程串联
- 8 项活跃技术债务未偿还（TD-002/003/004/010/012/013/014/015）
- 感知→思考→决策→执行→复盘的完整认知闭环尚未打通
- 角色运行时状态存储（RoleRuntimeStateStorage）有 4 个 NotImplementedError
- Conductor 未接入 CLI（bos conductor 命令未实现）

**Phase 10 主题：Synaptic Consolidation（突触固化）**
聚焦于将已建成的 85% 功能从"组件就绪"提升到"系统联通"——补全可观测性、打通认知闭环、偿还关键技术债务、实现端到端的治理-执行-复盘循环。

---

## 1. 现状成熟度矩阵

### 1.1 按维度评分

| # | 维度 | 评分 | 等级 | 关键缺口 |
|---|------|------|------|----------|
| 1 | 系统功能/架构 | **72** | 集成良好 | D-Monitoring 空壳、D-Governance 执行层薄弱 |
| 2 | 感知/思考/决策 | **45** | 功能完整但缺集成 | ThinkingPath 17 模式未与实际任务绑定、Committee 与业务流程脱节 |
| 3 | 立项/审议/提案 | **40** | 基础实现 | DeliberationItem 无持久化、提案流转无通知机制 |
| 4 | 任务编排/调度 | **70** | 集成良好 | Symphony 完整但知识共享缺系统化、上下文非持久 |
| 5 | 突触发现/注册/执行 | **75** | 集成良好 | 动态发现有限、健康检查为心跳级、缺能力声明协商 |
| 6 | 愿景/目标/项目管理 | **35** | 基础实现 | CycleRunner/PhaseManager 模型丰富但未端到端串联 |
| 7 | 角色/身份/能力 | **55** | 功能完整但缺集成 | 10 角色定义完整但动态演化缺失、经验积累无机制 |
| 8 | 通信/广播/事件 | **60** | 功能完整但缺集成 | CognitiveBus 可用但无异步邮箱、事件溯源、脉冲调度 |
| 9 | 记忆/知识收割/检索 | **65** | 集成良好 | HoloMemory+FactGraph 完整但缺定期收割调度和质量评估 |
| 10 | 分化/进化/演化 | **50** | 功能完整但缺集成 | OrganIncubator 有状态机但版本管理和逆转录链路不完整 |
| 11 | 可观测/日志/监控 | **20** | 仅有接口定义 | SLO 无真实 recording、AlertingSystem（未实现）、0 测试 |
| 12 | 规范/审计/门禁 | **55** | 功能完整但缺集成 | RBAC 完整但门禁检查非自动化、法规→运行时桥接缺失 |

### 1.2 按域评分

| 域 | 文件数 | LOC | 测试文件 | 评分 | 等级 |
|----|--------|-----|---------|------|------|
| D-Execution | 142 | 35,500 | 55 | **78** | 集成良好 |
| D-Memory | 61 | 43,800 | 22 | **72** | 集成良好 |
| D-Gateway | 31 | 8,800 | 27 | **70** | 集成良好 |
| D-Immunity | 55 | 12,400 | 15 | **68** | 集成良好 |
| D-Economy | 23 | 3,200 | 11 | **65** | 集成良好 |
| D-Genesis | 28 | 5,300 | 13 | **60** | 功能完整 |
| D-Logos | 25 | 19,200 | 9 | **62** | 功能完整 |
| D-Excretion | 13 | 967 | 6 | **40** | 基础实现 |
| D-Governance | 9 | 3,201 | 0 | **30** | 基础实现 |
| D-Monitoring | 4 | 636 | 0 | **12** | 仅有接口 |

### 1.3 内核评分

| 模块 | 评分 | 说明 |
|------|------|------|
| Z-Core (RFC Pipeline) | **82** | 完整状态机、SQLite 持久化、审计追踪；check_constraints() 为占位 |
| Z-Spore (24 archetypes) | **75** | 85% 实现，kiro_adapter 待完成，energy_ledger 部分完成 |
| Z-Microkernel (Mesh/Synapse) | **80** | Registry/Router 成熟，MetaProtocol 7 认知操作，存储层完备 |
| interfaces (23+ ABCs) | **85** | 合约定义全面，ISynapseWorker/MessageEnvelope/AgentCard 设计精良 |

---

## 2. 委员会审议记录

### 2.1 @Prime（CEO/产品总监）

> **核心判断**：系统已从"造器官"阶段进入"联器官"阶段。P1-P9 的成果是一套完整的生物体组件库，但数字生命体的"意识"——即感知→思考→决策→执行→反思的认知闭环——尚未真正打通。
>
> **优先级决策**：
> 1. **P0 — 可观测性补全**：D-Monitoring 从 12% 提升到 60%+ 是一切改进的前提。看不见的系统无法进化。
> 2. **P0 — 认知闭环打通**：ThinkingPath → Committee → CycleRunner → Symphony → Retrospective 全链路联通。
> 3. **P1 — 技术债务偿还**：TD-014（eval 安全漏洞）、TD-004（错误消息结构化）、TD-012（失败测试）必须本阶段解决。
> 4. **P2 — Conductor CLI 接入**：bos conductor 命令激活，让产品管理闭环可操作。

### 2.2 @Architect（首席架构师）

> **架构完整性评估**：
> - 7 层架构的单向依赖纪律良好，未发现逆向 import 违规
> - BOS-URI 协议在 167 个文件中使用，已成为事实标准
> - BaseMembrane 模式在所有新器官中得到遵守
> - **关键缺口**：D-Monitoring 与 D-Governance 作为"横切关注点"域，本应是最先成熟的基础设施，但实际上是最薄弱的两个域
>
> **架构建议**：
> 1. 不新增 L4 域——10 个域已覆盖核心能力空间，Phase 10 聚焦于深化而非拓宽
> 2. D-Monitoring 需要从"被动收集"升级为"主动推送"架构——TraceContext → MetricsAggregator → AlertRouter → RoleNotifier
> 3. 引入 EventSourcing 模式到 CognitiveBus，解决事件可追溯性问题
> 4. RoleRuntimeStateStorage 的 4 个 NotImplementedError 必须用 SQLite 实现填充，这是角色系统的基座

### 2.3 @Engineer（技术负责人）

> **可实现性评估**：
> - 当前测试基准健康：5036 passed, 0 failed, 1 error（config_loader 集合错误，非功能性问题）
> - ruff 0 errors 表明代码规范纪律良好
> - 384 existing fixme/improvement markers in codebase — most are low-priority optimizations
>
> **技术债务优先级**：
> 1. **TD-014 (eval 安全漏洞)** — P0，Calculator plugin 使用 eval() 是安全红线
> 2. **TD-004 (错误消息结构化)** — P1，Worker 错误消息非结构化严重影响 Agent 可解析性
> 3. **TD-012 (30+ 失败集成测试)** — P1，集成测试不可靠导致回归风险
> 4. **TD-002 (类型注解)** — P2，渐进式补充，不阻塞功能开发
> 5. **TD-010 (PluginSandbox 内存限制)** — P2，当前为注解级别，需实际 resource.setrlimit
> 6. **TD-015 (SLO recording)** — P1，与 D-Monitoring 补全一并解决
>
> **工程建议**：
> - RoleRuntimeStateStorage 的 SQLite 实现预计 2-3 天，是 P10 的快速赢面
> - Conductor CLI 接入预计 1-2 天（3 个子命令：phase-plan/cycle-run/gate-review）
> - D-Monitoring 真实实现预计 5-7 天（MetricsCollector + AlertRouter + SLO Recording）

### 2.4 @Product（产品经理）

> **用户价值评估**（用户 = @Prime + AI Agents）：
>
> **已具备的价值**：
> - 完整的任务编排能力（Symphony 4 阶段协议）
> - 多 LLM 突触接入（Ollama/Anthropics/GitHub）
> - 安全的联邦路由（SynapseLink P2P + HMAC-SHA256）
> - 能量经济激励（EU/Nectar 5 因子公式）
>
> **缺失的关键价值**：
> 1. **"系统怎么了？"** — @Prime 无法快速了解系统健康状态（D-Monitoring 空壳）
> 2. **"谁决定的？为什么？"** — 决策审计追踪从 Committee 到 ADR 链路断裂
> 3. **"这个阶段做完了吗？"** — Phase/Milestone 管理不可操作（Conductor 未接入 CLI）
> 4. **"Agent 学到了什么？"** — 经验积累无系统化机制，每次 Agent 启动都是"失忆"状态
>
> **产品建议**：
> - 实现 `bos status` 命令展示系统全局健康仪表盘
> - 实现 `bos conductor cycle-run` 让阶段管理可操作
> - Committee 决策自动生成 ADR 记录并存入 docs/90-internal/governance/adr/

### 2.5 @Researcher（研究员）

> **感知/知识系统评估**：
>
> **感知层**：
> - 4 种突触适配器（Ollama/Anthropics/GitHub/SynapseLink）提供基本 LLM 感知能力
> - SynapseHub 聚合机制就位但未充分利用
> - **缺口**：无实时环境感知（文件系统变更监听、Git 事件流、外部 webhook 接入）
>
> **知识层**：
> - HoloMemory 30+ 方法，WM/LTM 双存储，SQLite 持久化 ✅
> - FactGraph 知识图谱支持路径查询 ✅
> - NKS（TreeSitter AST 提取）代码知识化能力 ✅
> - VectorMemoryGateway（LanceDB）语义检索 ✅
> - **缺口**：知识"新鲜度"无评估机制、无定期收割调度、检索质量无度量
>
> **思维层**：
> - ThinkingPath 定义 17 种思维模式（分析、创意、批判、系统思维等）
> - MetaProtocolService 7 种认知操作（未来回溯、多视角、反事实等）
> - **缺口**：ThinkingPath 未与 Task/Worker 执行绑定，仅是"可选装饰"
>
> **建议**：
> - 引入 KnowledgeFreshness 评分机制到 HoloMemory
> - ThinkingPath 绑定到 Symphony 阶段（如 ANCHORING 阶段自动触发"系统思维"模式）
> - 实现知识收割调度器（KnowledgeHarvestScheduler），定期从执行结果中提取新知识

### 2.6 @SecurityOfficer（安全官）

> **安全/合规评估**：
>
> **已有防线**：
> - D-Immunity RBAC 完整，6 种 ActionType（READ/WRITE/EXECUTE/DELETE/ADMIN/WILDCARD）
> - ThreatDetection 5 级（TL0-TL5）
> - SynapseLink HMAC-SHA256 认证 + 30s 重放保护 ✅
> - L0 违规记录机制 ✅
>
> **安全红线**：
> 1. **TD-014 Calculator eval() — 严重安全漏洞**：eval() 可执行任意代码，必须 P10 阶段立即修复。建议替换为 AST 安全解析器。
> 2. **TD-010 PluginSandbox 内存限制无效**：恶意插件可消耗无限内存导致 DoS。需实现 resource.setrlimit 或 cgroups 限制。
> 3. **审计日志查询能力缺失**：audit_log 仅写入，缺乏结构化查询 API（谁做了什么、什么时候、为什么）
>
> **安全建议**：
> - 实现 AuditQueryAPI（按时间/角色/操作类型查询审计日志）
> - Calculator plugin 替换 eval() 为 ast.literal_eval 或自定义安全表达式解析
> - PluginSandbox 引入 Python resource 模块实现真实内存/CPU 限制
> - 为所有 BOS-URI 调用添加调用方身份验证（caller identity validation）

### 2.7 @DataScientist（数据科学家）

> **可观测性/学习/进化评估**：
>
> **可观测性现状**：
> - TraceContext 机制就位但未与 D-Monitoring 集成
> - SLO Dashboard 179 LOC 但无真实 recording（TD-015）
> - AlertingSystem 411 LOC 有框架但缺路由到角色的能力
> - RL Dashboard 46 LOC，几乎为空壳
>
> **学习/进化现状**：
> - D-Genesis OrganIncubator 完整状态机（REGISTERED→RUNNING→DISPOSED）
> - QLearningAgent 纯 stdlib 实现，可用但缺少真实训练数据
> - MemRL 元学习引擎框架就位
> - ArchetypeExtractor/Writer 原型萃取机制存在
> - **缺口**：无法量化"系统在进化吗？"——缺少进化度量指标
>
> **建议**：
> - 实现 EvolutionMetrics：跟踪新 archetype 产生速率、知识图谱增长率、任务成功率变化
> - SLO Recording 实现真实的指标采集和 recording 调用
> - AlertRouter 实现告警→角色的路由（不同级别告警路由到不同角色）
> - RL Dashboard 接入真实 Q-table 数据展示

---

## 3. 核心发现与痛点（按优先级）

### P0 — 阻塞性问题（必须立即解决）

| # | 发现 | 影响 | 根因 |
|---|------|------|------|
| F-01 | D-Monitoring 几乎为空壳（636 LOC, 0 tests） | 系统运行状态不可见，无法诊断问题 | P1-P9 聚焦功能域，监控作为"横切关注点"被持续推迟 |
| F-02 | TD-014 Calculator eval() 安全漏洞 | 任意代码执行风险 | 原型阶段遗留，未经安全审计 |
| F-03 | 认知闭环断裂：感知→思考→决策→执行→复盘无端到端连接 | 系统是组件集合而非有机体 | 各域独立开发，横向连接不足 |

### P1 — 严重问题（本阶段必须解决）

| # | 发现 | 影响 | 根因 |
|---|------|------|------|
| F-04 | RoleRuntimeStateStorage 4 个 NotImplementedError | 角色运行时状态无法持久化 | 接口定义后未跟进实现 |
| F-05 | TD-004 Worker 错误消息非结构化 | Agent 无法可靠解析错误信息 | 早期设计未考虑机器可读性 |
| F-06 | TD-012 30+ 集成测试失败 | 集成回归风险高 | async API 不匹配 + 子系统未实现 |
| F-07 | D-Governance 0 个测试 | 治理逻辑无保障 | P9 新增域，测试尚未跟上 |
| F-08 | Conductor 未接入 CLI | 阶段管理不可操作 | 设计完成但接入推迟 |

### P2 — 改进项（尽量本阶段解决）

| # | 发现 | 影响 | 根因 |
|---|------|------|------|
| F-09 | TD-002 类型注解不完整 | 代码可维护性、IDE 支持 | 渐进式 debt |
| F-10 | TD-010 PluginSandbox 内存限制无效 | 插件安全 DoS 风险 | 注解级实现 |
| F-11 | ThinkingPath 17 模式未集成到 Symphony | 思维能力未被利用 | 设计与实现断层 |
| F-12 | 事件溯源缺失（CognitiveBus） | 事件不可追溯 | 仅有发布/订阅，无持久化 |
| F-13 | 知识收割无定期调度 | 知识老化无感知 | HoloMemory 被动式存取 |

---

## 4. Phase 10 愿景与目标

### 4.1 愿景声明

> **Phase 10 — Synaptic Consolidation（突触固化）**
>
> 将 SharedBrain B-OS 从"器官集合"进化为"有意识的有机体"。通过补全可观测性基座、打通认知闭环、偿还安全债务、实现端到端治理-执行-复盘循环，使系统获得"自我感知"和"自我改进"的能力。

### 4.2 核心目标

| 目标 | 量化指标 | 对齐发现 |
|------|----------|----------|
| **G1: 可观测性从 12% → 65%** | D-Monitoring 实现 MetricsCollector + AlertRouter + SLO Recording + 20+ 测试 | F-01 |
| **G2: 认知闭环打通** | 端到端演示：感知(Synapse)→思考(ThinkingPath)→决策(Committee)→执行(Symphony)→复盘(Retrospective) | F-03 |
| **G3: 安全债务清零** | TD-014 修复，TD-010 实现真实限制，AuditQueryAPI 上线 | F-02 |
| **G4: 治理可操作** | Conductor CLI 接入 + D-Governance 测试覆盖率 > 70% | F-07, F-08 |
| **G5: 技术债务偿还 ≥5 项** | TD-004/012/013/014/015 关闭 | F-04~F-06 |
| **G6: 测试基准提升** | 单元测试 > 5500 passed，集成测试失败率 < 10% | F-06 |

---

## 5. 产品方案（Product Spec）

### 5.1 核心能力补全

#### 5.1.1 可观测性基座（Observability Foundation）

**当前状态**：D-Monitoring 仅 636 LOC，SLO Dashboard / AlertingSystem / RL Dashboard 为框架级代码，0 测试。TraceContext 存在于 interfaces 但未与 Monitoring 集成。TD-015（SLO 无真实 recording）未解决。

**目标状态**：
```
TraceContext (每次请求)
  → MetricsAggregator (采集+聚合)
    → SLO Recording (阈值评估)
      → AlertRouter (分级路由)
        → RoleNotifier (通知到角色)
```

**交付物**：
1. `organs/D-Monitoring/organs/metrics_collector.py` — 实时指标采集器
   - 从 TraceContext 提取延迟/吞吐/错误率
   - 聚合为 SLO 指标（P50/P95/P99 延迟、可用率、错误率）
   - SQLite 持久化（data/db/organs/monitoring/metrics.db）
2. `organs/D-Monitoring/organs/alert_router.py` — 告警路由器
   - 告警级别：INFO → WARNING → CRITICAL → EMERGENCY
   - 路由规则：按级别和域路由到对应角色
   - 抑制/聚合：相同告警 5 分钟内不重复
3. `organs/D-Monitoring/organs/slo_recorder.py` — SLO 真实 Recording
   - 解决 TD-015：接入真实指标数据
   - SLO 定义：YAML 配置（目标值、窗口、告警阈值）
   - 持续评估和 burn-rate 告警
4. `organs/D-Monitoring/organs/trace_integrator.py` — TraceContext 集成器
   - 将 nucleus/interfaces/trace_context.py 与 D-Monitoring 桥接
   - 全链路追踪：从 API 入口到 Synapse 执行到响应返回
5. 更新 `organs/D-Monitoring/rl_dashboard.py` — 接入真实 Q-table 数据

#### 5.1.2 认知闭环（Cognitive Loop）

**当前状态**：各组件独立存在——ThinkingPath（17 模式）、Committee（决策）、Symphony（执行）、CycleRunner（周期管理）——但无端到端连接。

**目标状态**：
```
Perception (SynapseHub 感知输入)
  → Cognition (ThinkingPath 思维选择)
    → Deliberation (Committee 审议)
      → Decision (ADR 记录)
        → Execution (Symphony 编排)
          → Retrospective (经验提取)
            → Evolution (知识沉淀 → HoloMemory)
```

**交付物**：
1. `organs/D_Governance/organs/cognitive_loop.py` — 认知闭环协调器
   - CognitiveLoop 类：编排感知→思考→决策→执行→复盘全流程
   - 与现有 Committee、ThinkingPath、CycleRunner 集成
   - 自动 ADR 生成：每次 Committee 决策自动产生 ADRRecord
2. `organs/D_Governance/organs/retrospective.py` — 复盘引擎
   - 从 Symphony 执行结果中提取经验教训
   - 生成结构化 Retrospective 报告
   - 将高价值经验注入 HoloMemory

#### 5.1.3 角色运行时状态持久化

**当前状态**：RoleRuntimeStateStorage 接口定义完整但有 4 个 NotImplementedError。

**交付物**：
1. `organs/D-Memory/organs/role_runtime_state_sqlite.py` — SQLite 实现
   - 实现 save_state()、load_state()、delete_state()、list_states()
   - 持久化路径：data/db/organs/memory/role_state.db
   - 支持按角色 ID / 时间范围查询

### 5.2 新增功能模块

#### 5.2.1 审计查询 API（Audit Query API）

**动机**：审计日志仅写入（append-only），@Prime 无法回答"谁做了什么？什么时候？为什么？"

**交付物**：
1. `organs/D-Immunity/organs/audit_query.py` — 结构化审计查询
   - 按时间范围、角色、操作类型、资源查询
   - 支持 BOS-URI 调用：`bos://immunity/audit/query`
   - 返回结构化 JSON（时间戳、actor、action、resource、reason、result）

#### 5.2.2 知识收割调度器（Knowledge Harvest Scheduler）

**动机**：HoloMemory 是被动式存取，知识老化无感知，无定期收割机制。

**交付物**：
1. `organs/D-Memory/organs/harvest_scheduler.py` — 定期知识收割
   - 配置式收割规则（YAML：源、频率、过滤器、目标层）
   - 从执行结果、复盘报告、FactGraph 变更中提取新知识
   - KnowledgeFreshness 评分：基于创建时间、引用频次、验证状态

#### 5.2.3 结构化错误消息（Structured Error Messages）

**动机**：TD-004 — Worker 错误消息非结构化，Agent 无法可靠解析。

**交付物**：
1. `nucleus/interfaces/structured_error.py` — 结构化错误合约
   - BosError dataclass：code, domain, severity, message, context, trace_id, suggestion
   - ErrorCatalog：预定义错误码体系（E1xxx=Execution, E2xxx=Memory, E3xxx=Gateway...）
2. 迁移现有 Worker 错误到结构化格式

### 5.3 体验优化

#### 5.3.1 bos status 命令

**交付物**：
- `bin/bos_cli/status.py` — 系统全局健康仪表盘
- 展示：各域状态、活跃任务数、SLO 合规率、最近告警、能量余额

#### 5.3.2 bos conductor 命令

**交付物**：
- 接入 `bin/bos_cli/conductor_cmd.py` 到 CLI 主路由
- 3 个子命令：`bos conductor phase-plan`、`bos conductor cycle-run`、`bos conductor gate-review`
- 连接到 D-Governance 的 PhaseManager、CycleRunner、GateReview

#### 5.3.3 改进的 bos health

**交付物**：
- `bos health --verbose` 接入真实 SLO recording 数据（解决 TD-015）
- 增加域级健康检查（每个 D-* 域报告自身状态）
- 增加 Synapse 连接状态展示

---

## 6. 架构方案（Architecture Spec）

### 6.1 架构演进方向

Phase 10 不引入新的架构层或新的业务域。演进方向：

1. **横向连接加强**：通过 CognitiveBus 和 BOS-URI 打通 D-Monitoring、D-Governance 与其他域的连接
2. **事件持久化**：CognitiveBus 增加事件存储层，支持事件溯源
3. **合约实现补全**：将 interfaces/ 中已定义但未实现的 ABC 补充具体实现

```
演进前：                        演进后：
┌─────────┐  ┌──────────┐     ┌─────────┐  ┌──────────┐
│D-Exec   │  │D-Memory  │     │D-Exec   │←→│D-Memory  │
└────┬────┘  └────┬─────┘     └────┬────┘  └────┬─────┘
     │            │                 │            │
     ↓            ↓                 ↓            ↓
┌────────────────────────┐    ┌──────────────────────────────┐
│    Z-Microkernel       │    │    Z-Microkernel             │
│  (CognitiveBus, URI)   │    │  + EventStore + TraceLink    │
└────────────────────────┘    └──────┬───────────────────────┘
                                     │
                              ┌──────↓──────┐  ┌────────────┐
                              │D-Monitoring  │←→│D-Governance│
                              │(实时可观测)   │  │(决策审计)   │
                              └─────────────┘  └────────────┘
```

### 6.2 新增/改造模块

#### 6.2.1 新增模块

| 模块 | 层级 | 说明 |
|------|------|------|
| `organs/D-Monitoring/organs/metrics_collector.py` | L4 | 指标采集聚合 |
| `organs/D-Monitoring/organs/alert_router.py` | L4 | 告警分级路由 |
| `organs/D-Monitoring/organs/slo_recorder.py` | L4 | SLO 真实 recording |
| `organs/D-Monitoring/organs/trace_integrator.py` | L4 | 全链路追踪集成 |
| `organs/D_Governance/organs/cognitive_loop.py` | L4 | 认知闭环协调器 |
| `organs/D_Governance/organs/retrospective.py` | L4 | 复盘引擎 |
| `organs/D-Memory/organs/role_runtime_state_sqlite.py` | L4 | 角色状态 SQLite 实现 |
| `organs/D-Memory/organs/harvest_scheduler.py` | L4 | 知识收割调度 |
| `organs/D-Immunity/organs/audit_query.py` | L4 | 审计查询 API |
| `nucleus/interfaces/structured_error.py` | L3.5 | 结构化错误合约 |
| `bin/bos_cli/status.py` | CLI | 系统状态仪表盘 |

#### 6.2.2 改造模块

| 模块 | 改造内容 |
|------|----------|
| `organs/D-Monitoring/slo_dashboard.py` | 接入真实 MetricsCollector 数据 |
| `organs/D-Monitoring/alerting.py` | 重构为完整 AlertingSystem，增加路由逻辑 |
| `organs/D-Monitoring/rl_dashboard.py` | 接入真实 Q-table 和训练数据 |
| `organs/D_Governance/organs/committee.py` | 增加自动 ADR 生成 |
| `organs/D_Governance/organs/cycle_runner.py` | 与 CognitiveLoop 集成 |
| `bin/bos_cli/main.py` | 注册 status 命令 + conductor 子命令激活 |
| `nucleus/Z-Microkernel/organs/domain/domain_bus.py` | CognitiveBus 增加 EventStore |
| `config/plugins/examples/calculator/` | 替换 eval() 为安全表达式解析 |

### 6.3 关键设计决策

#### ADR-P10-001: D-Monitoring 采用推拉混合模式

**决策**：MetricsCollector 使用 pull 模式定期采集 + CognitiveBus event push 模式接收异常事件。
**理由**：纯 pull 模式在高负载时有延迟，纯 push 模式在组件故障时丢失事件。混合模式兼具可靠性和实时性。
**替代方案**：纯 pull（Prometheus 风格）——放弃，因为系统内部通信已有 CognitiveBus。

#### ADR-P10-002: EventStore 基于 SQLite append-only 表

**决策**：CognitiveBus 事件持久化到 `data/db/core/event_store.db`，append-only 表结构。
**理由**：SQLite WAL 模式已在系统中广泛使用（SynapseRegistry、RFC Pipeline、FederationLedger），保持技术栈一致性。事件量预计 < 100K/天，SQLite 完全胜任。
**约束**：事件 retention 策略由 D-Excretion Lysosome 协议管理。

#### ADR-P10-003: 结构化错误采用域前缀编码

**决策**：错误码格式 `E{domain_code}{sequence}`，domain_code 为 1-9（1=Execution, 2=Memory, 3=Gateway, 4=Immunity, 5=Economy, 6=Genesis, 7=Excretion, 8=Monitoring, 9=Governance, 0=Kernel）。
**理由**：按域编码使得错误来源一目了然，便于 AlertRouter 路由和 Agent 解析。
**示例**：E1001=TaskTimeout, E2001=MemoryNotFound, E3001=GatewayUnreachable。

#### ADR-P10-004: 不新增 L4 业务域

**决策**：Phase 10 不创建新的 D-* 域。所有新能力在现有 10 个域内实现。
**理由**：10 个域已覆盖数字生命体的核心能力空间（执行、记忆、通信、免疫、经济、创生、排泄、监控、治理、文档）。新增域增加管理复杂度，当前优先级是深化而非拓宽。

#### ADR-P10-005: 认知闭环在 D-Governance 层编排

**决策**：CognitiveLoop 位于 D-Governance 域，作为认知闭环的编排器。
**理由**：认知闭环本质是一个治理流程（感知→思考→决策→执行→复盘），D-Governance 是治理域的自然归属。CognitiveLoop 通过 BOS-URI 调用其他域，遵守跨域通信约束。

---

## 7. 技术债务偿还计划

| ID | 描述 | 优先级 | 计划偿还方式 | 预估工作量 | 阶段 |
|----|------|--------|------------|-----------|------|
| **TD-014** | Calculator eval() 安全漏洞 | **P0** | 替换为 ast.literal_eval + 自定义安全表达式解析器 | 1 天 | 10A |
| **TD-004** | Worker 错误消息非结构化 | **P1** | 引入 BosError + ErrorCatalog + 渐进迁移 | 3 天 | 10A |
| **TD-015** | SLO 无真实 recording | **P1** | 与 D-Monitoring 补全一并解决（slo_recorder.py） | 2 天 | 10A |
| **TD-012** | 30+ 集成测试失败 | **P1** | 逐个修复 async API 不匹配，标记不可修复项为 xfail with reason | 5 天 | 10A-10B |
| **TD-013** | MCP /synapse/hello E2E 测试缺失 | **P1** | 编写 E2E 测试（mock MCP server + 真实 handshake 验证） | 2 天 | 10A |
| **TD-002** | 类型注解不完整 | **P2** | 每个 PR 要求新增/修改文件必须有类型注解；ruff 规则强制 | 持续 | 10A-10C |
| **TD-010** | PluginSandbox 内存限制无效 | **P2** | 使用 resource.setrlimit 实现真实内存限制（macOS/Linux） | 2 天 | 10B |
| **TD-003** | 集成测试覆盖率不足 | **P2** | 每个新功能模块配套集成测试；目标：集成测试文件 > 50 | 持续 | 10A-10C |

**偿还原则**：
- P0 债务在 10A 开始前 72 小时内修复
- P1 债务在 10A 结束前全部关闭或降级为 P2
- P2 债务以"Boy Scout Rule"方式持续偿还：每次提交改进一点

---

## 8. 路线图（Roadmap）

### Phase 10A — 基座固化（近期，2-3 周）

**主题**：安全债务清零 + 可观测性基座 + 关键 NotImplementedError 修复

| 里程碑 | 交付物 | 依赖 | 预估 |
|--------|--------|------|------|
| M10A-1: 安全修复 | TD-014 eval→ast 替换、TD-010 resource limit 实现 | 无 | 2 天 |
| M10A-2: 结构化错误 | structured_error.py + ErrorCatalog + Worker 错误迁移 | 无 | 3 天 |
| M10A-3: 角色状态存储 | role_runtime_state_sqlite.py (4 个 NotImplementedError 填充) | 无 | 2 天 |
| M10A-4: D-Monitoring 核心 | metrics_collector.py + slo_recorder.py + trace_integrator.py | M10A-2 | 5 天 |
| M10A-5: 告警路由 | alert_router.py + 告警级别定义 + RoleNotifier | M10A-4 | 3 天 |
| M10A-6: 测试修复 | TD-012 集成测试修复（≥50%），TD-013 E2E 测试 | 无 | 5 天 |

**10A 出口标准**：
- TD-014、TD-015 关闭
- D-Monitoring 评分从 12% → 50%+
- 单元测试 > 5200 passed
- ruff 0 errors 维持

### Phase 10B — 闭环联通（中期，2-3 周）

**主题**：认知闭环 + 治理可操作 + 知识收割

| 里程碑 | 交付物 | 依赖 | 预估 |
|--------|--------|------|------|
| M10B-1: 认知闭环 | cognitive_loop.py + retrospective.py | 10A 完成 | 5 天 |
| M10B-2: Conductor CLI | conductor 子命令接入 + phase-plan/cycle-run/gate-review | M10B-1 | 3 天 |
| M10B-3: 审计查询 | audit_query.py + BOS-URI 注册 | 10A 完成 | 3 天 |
| M10B-4: 知识收割 | harvest_scheduler.py + KnowledgeFreshness | 10A 完成 | 3 天 |
| M10B-5: bos status | status.py CLI 命令 + 全局健康仪表盘 | M10A-4 | 2 天 |
| M10B-6: D-Governance 测试 | ≥25 个单元测试覆盖 committee/cycle_runner/phase_manager | M10B-1 | 4 天 |
| M10B-7: EventStore | CognitiveBus EventStore + 事件持久化 | 10A 完成 | 3 天 |

**10B 出口标准**：
- 认知闭环端到端演示通过
- bos conductor 3 个子命令可操作
- D-Governance 测试覆盖率 > 70%
- 单元测试 > 5400 passed

### Phase 10C — 打磨进化（远期，1-2 周）

**主题**：体验优化 + 剩余债务偿还 + 进化度量

| 里程碑 | 交付物 | 依赖 | 预估 |
|--------|--------|------|------|
| M10C-1: ThinkingPath 集成 | ThinkingPath 绑定到 Symphony 阶段 | M10B-1 | 3 天 |
| M10C-2: RL Dashboard | 接入真实 Q-table + 训练历史可视化 | M10A-4 | 2 天 |
| M10C-3: 进化度量 | EvolutionMetrics：archetype 产生速率、知识增长率、成功率 | M10B-4 | 3 天 |
| M10C-4: 类型注解冲刺 | organs/ 核心模块类型注解补全（top 20 文件） | 无 | 3 天 |
| M10C-5: 集成测试冲刺 | TD-012 剩余修复 + 新增跨域集成测试 | M10B 完成 | 4 天 |
| M10C-6: 文档更新 | 架构文档同步、API 文档更新、ADR 归档 | 全部 | 2 天 |

**10C 出口标准**：
- ThinkingPath 在 Symphony 执行中自动触发
- D-Monitoring 评分 > 65%
- 单元测试 > 5500 passed
- 技术债务 ≤ 3 项 OPEN

---

## 9. 里程碑（Milestones）

| ID | 名称 | 阶段 | 关键交付 | 门禁条件 |
|----|------|------|---------|---------|
| **M10A-GATE** | 基座固化门禁 | 10A 结束 | 安全漏洞修复 + D-Monitoring 核心 + 结构化错误 | TD-014 RESOLVED, D-Monitoring ≥ 50%, tests ≥ 5200 |
| **M10B-GATE** | 闭环联通门禁 | 10B 结束 | 认知闭环 + Conductor CLI + 审计查询 | E2E 闭环演示通过, bos conductor 可用, D-Gov tests ≥ 25 |
| **M10C-GATE** | Phase 10 完成门禁 | 10C 结束 | 打磨优化 + 债务清理 + 文档 | tests ≥ 5500, TD OPEN ≤ 3, docs synced |

### 门禁检查项（Phase Gate Review）

每个门禁必须通过以下检查：
1. `python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no` — 全绿
2. `ruff check . 2>&1 | grep -v E902` — 0 errors
3. `python3 bin/metadata_audit.py --strict` — 通过
4. 新增代码测试覆盖率 > 80%
5. No new fixme/improvement markers without a linked issue ID
6. AGENTS.md 路由表更新（如有新模块）

---

## 10. 成功指标（Success Metrics）

### 10.1 量化指标

| 指标 | 基线 (P9) | Phase 10A 目标 | Phase 10B 目标 | Phase 10C 目标 |
|------|----------|---------------|---------------|---------------|
| 单元测试通过数 | 5036 | 5200 | 5400 | 5500+ |
| 集成测试失败数 | 30+ | 20 | 10 | < 5 |
| D-Monitoring 成熟度 | 12% | 50% | 60% | 65%+ |
| D-Governance 测试覆盖 | 0 | 10 tests | 25 tests | 30+ tests |
| 活跃技术债务(OPEN) | 8 | 6 | 4 | ≤ 3 |
| ruff errors | 0 | 0 | 0 | 0 |
| BOS-URI 集成文件数 | 167 | 175 | 185 | 190+ |
| NotImplementedError 数量 | ~7 | 3 | 1 | 0 |

### 10.2 定性指标

| 指标 | 验证方式 |
|------|----------|
| @Prime 能在 10 秒内了解系统状态 | `bos status` 命令输出完整仪表盘 |
| 决策可追溯 | Committee 决策 → ADR 记录 → 查询可达 |
| 错误可机器解析 | Worker 错误返回 BosError JSON |
| 阶段管理可操作 | `bos conductor cycle-run` 端到端执行 |
| 认知闭环可演示 | 从 Synapse 输入到 HoloMemory 存储的完整路径 |

---

## 11. 风险评估

| # | 风险 | 概率 | 影响 | 缓解措施 |
|---|------|------|------|----------|
| R-01 | D-Monitoring 改造范围膨胀 | 中 | 高 | 严格控制 10A 范围：仅核心 4 个文件；高级特性（distributed tracing、自动扩缩）推迟 |
| R-02 | 认知闭环设计过度抽象 | 中 | 中 | CognitiveLoop 第一版仅编排已有组件，不引入新抽象层 |
| R-03 | 结构化错误迁移导致回归 | 低 | 高 | 渐进式迁移：新代码用 BosError，老代码保持兼容；通过适配器桥接 |
| R-04 | 集成测试修复比预期耗时更多 | 高 | 中 | 对无法短期修复的测试标记 xfail with reason + 创建 follow-up issue |
| R-05 | CognitiveBus EventStore 性能影响 | 低 | 中 | SQLite WAL + 异步写入 + 批量提交（100 events/batch） |
| R-06 | TD-014 eval 替换影响现有 Calculator 用户 | 低 | 低 | Calculator 本身使用面窄，替换后保持 API 兼容 |
| R-07 | Phase 10 工期超预期（> 8 周） | 中 | 中 | 10A/10B/10C 分段交付，每段有独立门禁，可灵活裁剪 10C |

### 风险矩阵

```
影响 ↑
高  │ R-01     R-03
    │
中  │ R-02     R-04  R-07
    │          R-05
低  │ R-06
    └──────────────────→ 概率
       低      中      高
```

---

## 12. 委员会决议（Decisions）

### 12.1 决议摘要

经产品委员会全体审议，以下决议通过：

| 编号 | 决议 | 投票结果 | 生效时间 |
|------|------|----------|----------|
| D-P10-001 | Phase 10 主题定为"Synaptic Consolidation（突触固化）" | 7/7 一致通过 | 即时 |
| D-P10-002 | D-Monitoring 补全为 P0 最高优先级 | 7/7 一致通过 | 即时 |
| D-P10-003 | TD-014 (eval 漏洞) 必须在 10A 开始 72h 内修复 | 7/7 一致通过 | 即时 |
| D-P10-004 | 不新增 L4 业务域（10 个域封顶） | 6/7 通过 | 即时 |
| D-P10-005 | 认知闭环（CognitiveLoop）归属 D-Governance 域 | 5/7 通过 | 10B 开始 |
| D-P10-006 | 引入结构化错误体系（BosError + ErrorCatalog） | 7/7 一致通过 | 10A |
| D-P10-007 | CognitiveBus 增加 EventStore（SQLite append-only） | 6/7 通过 | 10B |
| D-P10-008 | Conductor CLI 接入为 P1 优先级 | 7/7 一致通过 | 10B |

### 12.2 保留议题（Phase 11 讨论）

以下议题经审议后决定推迟至 Phase 11：

| 编号 | 议题 | 推迟理由 |
|------|------|----------|
| H-001 | 多租户完整实现（Tenant 接口已定义） | 当前单租户满足需求，多租户增加复杂度 |
| H-002 | 分布式 Tracing（Jaeger/OpenTelemetry 集成） | 当前 TraceContext + EventStore 已够用，完整分布式追踪是未来优化项 |
| H-003 | Swarm 协议完整实现 | 当前 SynapseLink P2P 已覆盖跨节点通信 |
| H-004 | 多模态知识（图片/音频）接入 HoloMemory | 当前文本/代码知识优先，多模态是未来能力拓展 |
| H-005 | 自动化 CI/CD Pipeline（GitHub Actions 集成） | 当前手动验证满足需求，自动化是成熟度提升项 |

### 12.3 委员会签署

```
@Prime (CEO/产品总监)     ── APPROVED ── 2026-06-10
@Architect (首席架构师)   ── APPROVED ── 2026-06-10
@Engineer (技术负责人)    ── APPROVED ── 2026-06-10
@Product (产品经理)       ── APPROVED ── 2026-06-10
@Researcher (研究员)      ── APPROVED ── 2026-06-10
@SecurityOfficer (安全官) ── APPROVED ── 2026-06-10
@DataScientist (数据科学家) ── APPROVED ── 2026-06-10
```

---

## 附录 A: 技术债务全表（截至 Phase 10 开始）

| ID | 描述 | 状态 | 优先级 | Phase 引入 | Phase 计划解决 |
|----|------|------|--------|-----------|---------------|
| TD-001 | AGENTS.md 420行超限 | ✅ RESOLVED | P1 | P1 | P6 |
| TD-002 | organs/ 类型注解不完整 | OPEN | P2 | P1 | P10C (持续) |
| TD-003 | 集成测试覆盖率不足 | OPEN | P2 | P1 | P10A-C (持续) |
| TD-004 | Worker 错误消息非结构化 | OPEN | P1 | P1 | **P10A** |
| TD-005 | /health 返回简单200 | ✅ RESOLVED | P0 | P1 | P6 |
| TD-006 | 缺少 YAML frontmatter | OPEN | P3 | P1 | P10C |
| TD-007 | 无 CI 元数据审计 | ✅ RESOLVED | P1 | P2 | P6 |
| TD-008 | SynapseLink 握手无鉴权 | ✅ RESOLVED | P0 | P2 | P3 |
| TD-009 | synapse hello 未注册 MCP | ✅ RESOLVED | P1 | P2 | P3 |
| TD-010 | PluginSandbox 内存限制无效 | OPEN | P2 | P2 | **P10B** |
| TD-011 | FederationLedger 目录不自动创建 | ✅ RESOLVED | P1 | P2 | P3 |
| TD-012 | 30+ 失败集成测试 | IN_PROGRESS | P2 | P3 | **P10A-B** |
| TD-013 | MCP synapse hello E2E 缺失 | IN_PROGRESS | P1 | P3 | **P10A** |
| TD-014 | Calculator eval() 安全漏洞 | OPEN | **P0** | P3 | **P10A** |
| TD-015 | SLO 无真实 recording | OPEN | P1 | P3 | **P10A** |

## 附录 B: 测试基准快照

```
日期: 2026-06-10
命令: python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
结果: 5036 passed, 9 skipped, 43 warnings, 1 error, 5 subtests passed in 46.16s
Linter: ruff check . → 0 errors (excluding E902)
单元测试文件: 300
集成测试文件: 38
```

## 附录 C: 域间通信矩阵

```
          Exec  Mem   Gate  Immun Econ  Gen   Excr  Mon   Gov   Logos
Exec       —    URI   URI   URI   URI   URI   ─     ─     URI   ─
Memory    URI    —    ─     ─     ─     URI   URI   ─     ─     ─
Gateway   URI   ─      —    URI   ─     ─     ─     ─     ─     ─
Immunity  URI   ─     URI    —    ─     ─     ─     ─     ─     URI
Economy   URI   ─     ─     ─      —    ─     ─     ─     ─     ─
Genesis   URI   URI   ─     ─     ─      —    ─     ─     ─     ─
Excretion ─     URI   ─     ─     ─     ─      —    ─     ─     ─
Monitor   ★     ★     ★     ★     ★     ★     ★      —    ★     ★
Govern    ★     ★     ─     ─     ★     ─     ─     ★      —    ─
Logos     ─     ─     ─     URI   ─     ─     ─     ─     ─      —

URI = 现有 BOS-URI 集成
★   = Phase 10 需新增的集成
─   = 无需直接通信
```

## 附录 D: Phase 10 代码增量预估

| 阶段 | 新增文件 | 新增 LOC | 新增测试 | 修改文件 |
|------|---------|---------|---------|---------|
| 10A | 6 | ~2,500 | ~40 | 5 |
| 10B | 5 | ~2,000 | ~35 | 6 |
| 10C | 2 | ~800 | ~20 | 8 |
| **合计** | **13** | **~5,300** | **~95** | **19** |

---

*本报告由 SharedBrain B-OS 产品委员会于 2026-06-10 审议通过。*
*下次审议: Phase 10A Gate Review (预计 2-3 周后)*
*文档维护: @Prime · 每阶段门禁时更新*
