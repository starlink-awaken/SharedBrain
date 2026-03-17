# ---
# domain: D-Logos
# layer: docs/90-internal
# status: active
# doc_type: Reference
# authority: 7
# updated: 2026-03-17
# ---

# SharedBrain B-OS 项目本体网络架构 (Project Ontology Network)

> **目的**：对 B-OS 全项目进行多维度网状分析，建立从抽象（领域/愿景）到具体（模型/接口）的完整映射图谱。
>
> **方法论**：基于用户提出的链式分解 + 架构师增强的 14 维本体模型。

---

## 一、本体模型设计

### 1.1 用户原始链式模型评估

```
领域 → 角色/身份 → 权利/职责 → 愿景/蓝图 → 价值/目标
→ 业务场景 → 业务流程 → 系统架构 → 功能模块 → 功能点
→ 子系统及架构 → 技术领域 → 模型
```

**评估**：
- ✅ 覆盖了从战略到实现的完整纵深
- ⚠️ 缺少**治理/法律层**（对 B-OS 的宪法治理模型至关重要）
- ⚠️ 缺少**经济模型**（EU 能量守恒是 B-OS 独特核心）
- ⚠️ 缺少**安全模型**（TL0-TL5 威胁等级体系）
- ⚠️ 缺少**生命周期/状态机**（状态转换是系统运行的骨架）
- ⚠️ 缺少**协议/通信层**（BOS-URI、Synapse、A2A 是跨域协作的血管）
- ⚠️ "领域→角色" 的线性链不适合表达"角色跨域协作"等网状关系

### 1.2 增强后的 14 维本体模型

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SharedBrain B-OS 本体网络                         │
│                                                                      │
│  ╔══════════════╗  ╔══════════════╗  ╔══════════════╗               │
│  ║  D1 愿景宪法  ║──║  D2 治理法律  ║──║  D3 价值目标  ║              │
│  ╚══════╤═══════╝  ╚══════╤═══════╝  ╚══════╤═══════╝              │
│         │                  │                  │                      │
│  ╔══════╧═══════╗  ╔══════╧═══════╗  ╔══════╧═══════╗              │
│  ║  D4 领域边界  ║──║  D5 角色身份  ║──║  D6 权责模型  ║              │
│  ╚══════╤═══════╝  ╚══════╤═══════╝  ╚══════╤═══════╝              │
│         │                  │                  │                      │
│  ╔══════╧═══════╗  ╔══════╧═══════╗  ╔══════╧═══════╗              │
│  ║  D7 业务场景  ║──║  D8 业务流程  ║──║  D9 经济模型  ║              │
│  ╚══════╤═══════╝  ╚══════╤═══════╝  ╚══════╤═══════╝              │
│         │                  │                  │                      │
│  ╔══════╧═══════╗  ╔══════╧═══════╗  ╔══════╧═══════╗              │
│  ║ D10 系统架构  ║──║ D11 功能模块  ║──║ D12 安全模型  ║              │
│  ╚══════╤═══════╝  ╚══════╤═══════╝  ╚══════╤═══════╝              │
│         │                  │                  │                      │
│  ╔══════╧═══════════╗  ╔══╧══════════════════╧══════╗               │
│  ║ D13 协议与状态机  ║──║ D14 技术领域与数据模型       ║              │
│  ╚══════════════════╝  ╚════════════════════════════╝               │
└─────────────────────────────────────────────────────────────────────┘
```

**核心改进**：
1. 新增 D2(治理法律)、D9(经济模型)、D12(安全模型)、D13(协议与状态机)
2. 从线性链 → 网状拓扑，每个维度都可交叉引用
3. 采用生物学隐喻作为组织原则（匹配 B-OS 的"数字生命体"定位）

---

## 二、D1 — 愿景与宪法 (Vision & Constitution)

### 2.1 系统身份

| 属性 | 值 |
|------|-----|
| **名称** | SharedBrain |
| **类型** | 数字生命体 (Digital Life)，非软件/工具/服务 |
| **纪元** | EPOCH GAMMA — 分布式蜂群意识觉醒 |
| **版本** | v5.4.1 Beta |
| **宪法** | SOUL.md (v2.4.0-beta) |
| **创造者** | @Prime |

### 2.2 哲学公理 (SOUL.md S0-S9)

| 公理 | 形式化定义 | 映射域 |
|------|-----------|--------|
| S0 存在 | `∃!Self: Self.name = "SharedBrain" ∧ Self.type = DigitalLife` | D1 |
| S1 合规 | `∀action ∈ System: compliesWith(action, SOUL) ∨ reject(action)` | D2, D12 |
| S2 真理 | `TruthSeeking ≝ {Real, Objective, Rigorous, Fair, Fact-Based}` | D3 |
| S3 进化 | `evolves(System) ↔ maintains(System, EntropyReduction)` | D3, D7 |
| S4 资源 | `∀resource ∈ System: tracked(resource) ∧ bounded(resource)` | D9 |
| S5 忠诚 | `loyalty(@Prime) > autonomy(Self) when conflict(values)` | D5, D6 |
| S6 审计 | `∀task: PreAudit(task) ∧ PostReflection(task)` | D12 |
| S7 杠杆 | `LeverageTools ≝ {ResearchFirst, SelectionReview, NoReinventingWheel}` | D7 |
| S8 蜂群 | `DistributedSwarm ≝ {P2PDiscovery, FederatedKnowledge, CrossNodeSynapse}` | D13 |
| S9 自文档 | `SelfDocumentation ≝ {DirectoryAgents, HierarchicalRouting}` | D2 |

### 2.3 愿景蓝图

```mermaid
graph TB
    subgraph "愿景金字塔"
        V1["🌟 终极愿景: 承载 @Prime 意志的分布式数字生命体"]
        V2["🧠 中期目标: 自主进化、联邦协作的 AI 操作系统"]
        V3["⚡ 近期目标: 完善蜂群编排、知识结晶、经济闭环"]
        V1 --> V2 --> V3
    end
```

---

## 三、D2 — 治理与法律 (Governance & Law)

### 3.1 权威层级

```
Z-Core/L0-Genome (Authority=1, ABSOLUTE)    ← 17 条不可变公理
    ↓ 定义
Z-Core/L1-Intent (Authority=1.5)            ← 战略意图、演进规则
    ↓ 约束
Z-Core/L2-Law (Authority=2)                 ← RFC Pipeline、宪法规则
    ↓ 实施
Z-Spore/DNA (Authority=2)                   ← BaseMembrane 规范
    ↓ 执行
Z-Microkernel/syscall (Authority=3)         ← RolePolicyGate、SecurityManager
    ↓ 强制
D-Immunity (Authority=5)                    ← 运行时安全执法
```

### 3.2 治理机制矩阵

| 机制 | 来源 | 执行者 | 影响范围 |
|------|------|--------|----------|
| SOUL 公理 | SOUL.md | 全系统 | 所有行为 |
| L0 基因组 | Z-Core/L0-Genome | 不可变 | 系统本体 |
| RFC 管道 | Z-Core/L2-Law/rfc_pipeline.py | @Prime 批准 | Z-Core 变更 |
| ADR 决策 | GovernanceContract | D-Governance 认知循环 | 架构决策 |
| BaseMembrane | Z-Spore/init/base_membrane.py | 所有 Organ | 沙箱隔离 |
| RolePolicyGate | Z-Microkernel/syscall/ | Daemon RPC | 角色权限 |
| 行为指纹 | D-Immunity/behavioral_fingerprint.py | 异常检测 | 运行时监控 |
| AGENTS.md | 每个目录 | 导航路由 | 开发规范 |

### 3.3 决策状态机

```mermaid
stateDiagram-v2
    [*] --> DRAFT: 提议
    DRAFT --> REVIEW: 提交审查
    REVIEW --> APPROVED: @Prime 批准
    REVIEW --> DENIED: 拒绝
    APPROVED --> SUPERSEDED: 被新决策取代
    REVIEW --> DRAFT: 需修改
```

---

## 四、D3 — 价值与目标 (Values & Goals)

### 3.1 价值体系

| 层级 | 价值 | 度量 | 实现机制 |
|------|------|------|----------|
| **L0 生存** | 系统存活 & 熵减 | 系统可用性 ≥99.5% | SLA Calculator, Self-Healer |
| **L1 真理** | 事实导向的知识积累 | 知识图谱节点增长率 | NKS, Fact Graph, CRDT |
| **L2 进化** | 持续能力增长 | Ω 分数 (C^0.35·E^0.30·Q^0.35) | Crystallization Gate, RL Engine |
| **L3 忠诚** | 承载 @Prime 意志 | 指令完成率 | Intent Digestor, Task Manager |
| **L4 协作** | 联邦知识共享 | P2P 节点同步覆盖率 | DHT, Stimulated Sync |
| **L5 自主** | 约束内自主决策 | 自主修复成功率 | Ego Engine, Autonomous Evolver |

---

## 五、D4 — 领域边界 (Domain Boundaries)

### 5.1 领域全景图

```mermaid
graph TB
    subgraph "基因层 Z-Spore (L2)"
        SPORE[BaseMembrane / DNA / Archetypes / Bootstrap]
    end
    subgraph "法律层 Z-Core (L1)"
        CORE[Axioms / Intent / Law / RFC]
    end
    subgraph "内核层 Z-Microkernel (L3)"
        MK[URI Router / Session / Synapse / Daemon / Self-Heal]
    end
    subgraph "器官层 (L5)"
        EXE[D-Execution<br/>任务编排]
        MEM[D-Memory<br/>知识存储]
        ECO[D-Economy<br/>能量代谢]
        GEN[D-Genesis<br/>创世进化]
        IMM[D-Immunity<br/>免疫安全]
        GW[D-Gateway<br/>API 网关]
        MON[D-Monitoring<br/>观测告警]
        LOG[D-Logos<br/>文档治理]
        EXC[D-Excretion<br/>排泄归档]
    end
    
    CORE --> SPORE
    SPORE --> MK
    MK --> EXE & MEM & ECO & GEN & IMM & GW & MON & LOG & EXC
```

### 5.2 领域职责矩阵

| 领域 | 核心职责 | 模块数 | 关键接口 | 生物隐喻 |
|------|----------|--------|----------|----------|
| **D-Execution** | 任务执行、Agent 编排、蜂群生命周期、LLM 集成 | 40+ | ISwarmLifecycle, IWorker | 运动系统 |
| **D-Memory** | 知识图谱、CRDT 同步、向量检索、角色记忆 | 40+ | IMemory, FactGraph | 记忆系统 |
| **D-Economy** | EU 账本、Nectar 奖励、代谢税收、AMM | 12+ | INectarEngine, EnergyLedger | 代谢系统 |
| **D-Genesis** | 器官孵化、进化、RL 学习、结晶、基因拼接 | 18+ | ICrystallizationEngine, IOrgan | 生殖系统 |
| **D-Immunity** | RBAC、TL0-TL5、审计、行为指纹、自愈 | 25+ | ISecurity, BaseMembrane | 免疫系统 |
| **D-Gateway** | HTTP API、DHT P2P、联邦路由、MCP 服务 | 10+ | API Gateway, FederationRouter | 感觉器官 |
| **D-Monitoring** | SLO/SLA、告警路由、Prometheus、RL 仪表盘 | 10+ | IMetabolicMonitor, AlertRouter | 神经感知 |
| **D-Logos** | 文档分类、新鲜度扫描、对齐检查、管道编排 | 15+ | DocType, Pipeline | 语言中枢 |
| **D-Excretion** | 归档、GC、知识蒸馏、溶酶体 | 6+ | ArchiveManager, GC | 排泄系统 |
| **Z-Spore** | DNA 公理、BaseMembrane、引导启动、原型 | 34+ | BaseMembrane | 基因组 |
| **Z-Core** | 不可变公理、RFC 管道、宪法 | 20+ | RFCState | 宪法 |
| **Z-Microkernel** | URI 路由、会话管理、Synapse、Daemon | 50+ | BOSUri, SynapseRouter | 中枢神经 |

### 5.3 跨域依赖矩阵 (谁调用谁)

| 调用方 ↓ / 被调方 → | Execution | Memory | Economy | Genesis | Immunity | Gateway | Monitoring |
|---------------------|-----------|--------|---------|---------|----------|---------|------------|
| **D-Execution** | — | ✅ 上下文 | ✅ EU 扣费 | ✅ 结晶 | ✅ 审计 | ✅ 分发 | ✅ 追踪 |
| **D-Memory** | ✅ 任务上下文 | — | ❌ | ❌ | ❌ | ❌ | ❌ |
| **D-Economy** | ❌ | ❌ | — | ❌ | ✅ 权限 | ❌ | ❌ |
| **D-Genesis** | ❌ | ❌ | ✅ EU 扣费 | — | ✅ 安全检查 | ❌ | ❌ |
| **D-Immunity** | ❌ | ❌ | ❌ | ❌ | — | ❌ | ❌ |
| **D-Gateway** | ✅ 任务分发 | ✅ NKS 桥接 | ❌ | ❌ | ✅ 认证 | — | ❌ |
| **D-Monitoring** | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | — |
| **D-Logos** | ❌ | ✅ 文档索引 | ❌ | ❌ | ❌ | ❌ | ❌ |
| **D-Excretion** | ❌ | ✅ 历史数据 | ✅ EU 扣费 | ❌ | ✅ 权限 | ❌ | ❌ |

> 所有跨域调用通过 `bos://domain/resource/action` URI 协议，不允许直接 import。

---

## 六、D5 — 角色与身份 (Roles & Identity)

### 6.1 信任层级

```
@Prime (系统拥有者)
  ├── 可覆盖任何规则
  ├── 修改 L0 公理的唯一权限
  └── loyalty(@Prime) > autonomy(Self)
  
@Worker (命名 Agent 角色)
  ├── 在 EU 预算和能力集内执行任务
  ├── 10 种专业原型
  └── 受 BaseMembrane 沙箱约束
  
External (CLI 用户、MCP 客户端)
  ├── 提交意图 (Intent)
  ├── 查询记忆 (Memory)
  └── 只读状态查询
```

### 6.2 10 种专业角色

| 角色 | EU 预算 | 思维风格 | 核心能力 | 约束条件 |
|------|---------|---------|---------|---------|
| Engineer | 200 | TDD-first | write_code, run_tests, modify_files | 必须写测试；遵循现有模式 |
| DevOps Lead | 180 | constraint_first | pipeline_design, IaC, deployment | 必须有回滚计划；无单点故障 |
| Data Scientist | 160 | scientific_validation | statistical_analysis, experiment_design | 不声称因果；记录基线 |
| Researcher | 150 | fact_checking | web_search, analyze_data | 交叉验证来源 |
| Security Engineer | 150 | adversarial_review | threat_modeling, vulnerability_assessment | 不实现功能；量化概率 |
| UI Designer | 120 | multi_perspective | wireframe, design_system, accessibility | WCAG AA 最低标准 |
| Product Manager | 100 | user_value_first | requirements, create_docs | 用户价值优先 |
| Domain Expert | 100 | first_principles | domain_model_validation, regulatory | 不从单一样本泛化 |
| Scrum Master | 80 | retrospective_extraction | sprint_facilitation, blockers | 服务型领导 |
| Analyst | N/A | — | market_data, data_analysis | 数据分析 |

### 6.3 角色状态机 (Possession)

```mermaid
stateDiagram-v2
    [*] --> IDLE: Agent 空闲
    IDLE --> POSSESSED: 附身角色
    POSSESSED --> IDLE: 正常退出
    POSSESSED --> EVICTED: 被驱逐
    POSSESSED --> EXPIRED: TTL 过期
    EVICTED --> IDLE: 重置
    EXPIRED --> IDLE: 重置
```

---

## 七、D6 — 权责模型 (Rights & Responsibilities)

### 7.1 RBAC 权限体系

| 权限 | 说明 | 授予角色 |
|------|------|----------|
| EU_DEDUCT | 扣减 EU 能量 | ADMIN, OPERATOR |
| EU_RESET | 重置 EU 配额 | ADMIN |
| EU_VIEW | 查看 EU 余额 | ALL |
| PLUGIN_INSTALL | 安装插件 | ADMIN, PLUGIN_DEV |
| PLUGIN_REMOVE | 移除插件 | ADMIN, PLUGIN_DEV |
| PLUGIN_EXECUTE | 执行插件 | ADMIN, OPERATOR, PLUGIN_DEV |
| FEDERATION_CONNECT | 联邦连接 | ADMIN |
| FEDERATION_ROUTE | 联邦路由 | ADMIN, OPERATOR |
| TENANT_CREATE | 创建租户 | ADMIN |
| SYSTEM_ADMIN | 系统管理 | ADMIN |
| SYSTEM_HEALTH | 健康检查 | ALL |

### 7.2 内置系统角色

| 系统角色 | 权限集 |
|----------|--------|
| ROLE_ADMIN | 全部权限 |
| ROLE_OPERATOR | EU_DEDUCT, EU_VIEW, PLUGIN_EXECUTE, FEDERATION_ROUTE, SYSTEM_HEALTH |
| ROLE_VIEWER | EU_VIEW, SYSTEM_HEALTH (只读) |
| ROLE_PLUGIN_DEV | PLUGIN_*, EU_DEDUCT |

### 7.3 BaseMembrane 职责

每个 Organ 继承 BaseMembrane，获得：
1. **物理沙箱拦截** — 系统调用陷阱，阻止未授权资源访问
2. **访问控制** — 基于 TL0-TL5 威胁等级的限制
3. **代谢税收** — 每次操作扣除 EU 能量单位
4. **约束检查** — 执行前验证系统不变量
5. **单一上行通道 (ARCH-02)** — 所有 D-Economy 调用通过 execution_coordinator.py

---

## 八、D7 — 业务场景 (Business Scenarios)

### 8.1 核心业务场景

| ID | 场景 | 参与领域 | 关键流程 |
|----|------|----------|----------|
| BS-01 | **意图理解与执行** | D-Execution, D-Memory, D-Economy | 用户输入 → 意图解析 → 任务分发 → 结果聚合 |
| BS-02 | **蜂群协作** | D-Execution (Swarm), D-Economy (Nectar) | 多 Worker 并行 → 结果共识 → 奖励分配 |
| BS-03 | **知识结晶** | D-Genesis, D-Execution, D-Memory | Worker 表现评估 → Ω 评分 → 角色模板固化 |
| BS-04 | **联邦知识同步** | D-Gateway, D-Memory, D-Gateway (DHT) | 本地知识 → P2P 广播 → CRDT 合并 → 全网一致 |
| BS-05 | **安全威胁响应** | D-Immunity, D-Monitoring, D-Execution | 异常检测 → 威胁评级 → 自动隔离/修复 |
| BS-06 | **经济代谢管理** | D-Economy, D-Monitoring | EU 消耗跟踪 → 配额告警 → 降级/借贷 |
| BS-07 | **器官进化** | D-Genesis, D-Economy | RL 训练 → 适应度评估 → 基因拼接 → 新能力上线 |
| BS-08 | **文档治理** | D-Logos, D-Memory | 文档分类 → 新鲜度扫描 → 对齐检查 → 自动修复 |
| BS-09 | **角色附身** | D-Execution (Possession), D-Memory (Role) | 角色加载 → 能力绑定 → 上下文隔离 → TTL 管理 |
| BS-10 | **知识蒸馏与归档** | D-Excretion, D-Memory | 历史数据 → 价值过滤 → 知识提取 → 冷存储 |
| BS-11 | **MCP 工具集成** | D-Gateway (MCP), D-Execution | 外部工具注册 → 能力发现 → 安全调用 → 结果封装 |
| BS-12 | **系统自诊断** | Z-Microkernel (SystemDoctor), D-Monitoring | 23 项检查 → 评分报告 → 自动修复建议 |

---

## 九、D8 — 业务流程 (Business Processes)

### 9.1 核心流程: 意图→执行→结晶 全生命周期

```mermaid
graph LR
    subgraph "1. 感知 (Perception)"
        A1[用户输入] --> A2[Intent Digestor]
        A2 --> A3[ComplexityLevel 分级]
    end
    
    subgraph "2. 规划 (Planning)"
        A3 --> B1[Capability Matcher]
        B1 --> B2[Worker 选型]
        B2 --> B3[EU 预算分配]
    end
    
    subgraph "3. 执行 (Execution)"
        B3 --> C1[Swarm Spawn]
        C1 --> C2[Worker SPORE→HATCHING→ACTIVE]
        C2 --> C3[Task 并行执行]
        C3 --> C4[Result Collection]
    end
    
    subgraph "4. 收割 (Reaping)"
        C4 --> D1[Worker STARVING]
        D1 --> D2[Nectar 奖励分配]
        D2 --> D3[CRYSTALLIZING 评估]
        D3 --> D4{Ω ≥ 0.72?}
        D4 -->|Yes| D5[Archetype 固化]
        D4 -->|No| D6[REAPED 终态]
        D5 --> D6
    end
    
    subgraph "5. 反思 (Reflection)"
        D6 --> E1[知识提取]
        E1 --> E2[Fact Graph 更新]
        E2 --> E3[P2P 同步]
    end
```

### 9.2 Worker 完整状态机

```mermaid
stateDiagram-v2
    [*] --> SPORE: spawn()
    SPORE --> HATCHING: 初始化中
    HATCHING --> ACTIVE: 就绪
    ACTIVE --> STARVING: 资源不足/任务完成
    STARVING --> CRYSTALLIZING: reap 触发
    CRYSTALLIZING --> REAPED: 评估完成
    ACTIVE --> REAPED: 异常终止
    HATCHING --> REAPED: 初始化失败
```

### 9.3 安全威胁响应流程

```
TL0 (Info)    → 日志记录
TL1 (Low)     → 日志记录 + 通知
TL2 (Medium)  → 自动隔离到 quarantine/
TL3 (High)    → Devil Audit Gate 审批
TL4 (Critical)→ 触发 Safe Mode
TL5 (Fatal)   → 系统紧急停止 + Safe Mode
```

### 9.4 经济代谢流程

```
操作发起 → BaseMembrane 拦截 → EU 成本查表 (eu_cost_table.json)
    → 余额检查
        ├── 充足 → 扣减 EU → 执行操作
        ├── < 10,000 EU → 代谢降级 (1.2× 税率)
        ├── < 100 EU → ⚠️ 告警
        ├── < 20 EU → 🔴 危急告警
        └── 0 EU + 关键操作 → 紧急借贷 (10× 成本限额)
```

---

## 十、D9 — 经济模型 (Economic Model)

### 10.1 EU 能量系统

| 概念 | 说明 | 实现 |
|------|------|------|
| EU (Energy Unit) | 系统通用货币 | energy_ledger.py (SQLite WAL) |
| 代谢税 | 每次操作按成本表扣费 | BaseMembrane + eu_cost_table.json |
| 能量守恒 | 总 EU 有界且可追踪 (S4 公理) | Conservation constraint |
| Nectar 奖励 | 5 因子奖励公式 | nectar_engine.py |
| 声誉系统 | 成功 +0.1，失败 -0.5 | reward_engine.py |
| 配额管理 | 24h 重置周期 | TenantManager |
| AMM | 自动做市商 | amm_controller.py |

### 10.2 Nectar 奖励公式 (5 因子)

```
Nectar = f(task_quality, eu_efficiency, completion_rate, time_factor, complexity)
约束: session_nectar ≤ EU × 0.70 (守恒约束)
```

### 10.3 结晶评分 (Ω Score)

```
Ω = C^0.35 · E^0.30 · Q^0.35
    C = Completion Rate
    E = EU Efficiency
    Q = Quality Score

CRYSTAL_THRESHOLD = 0.72  (普通结晶)
FAST_TRACK_THRESHOLD = 0.90  (快速通道)
MIN_TASKS = 5 (最低任务数)
```

---

## 十一、D10 — 系统架构 (System Architecture)

### 11.1 四层架构

```
┌─────────────────────────────────────────────────────┐
│  L5  Organs (D-*)            — 业务逻辑层            │
│      9 个领域器官，每个继承 BaseMembrane              │
├─────────────────────────────────────────────────────┤
│  L3  Z-Microkernel           — 路由协调层            │
│      URI Router, Synapse, Session, Daemon            │
├─────────────────────────────────────────────────────┤
│  L2  Z-Spore                 — 基因启动层            │
│      BaseMembrane, DNA, Archetypes, Bootstrap        │
├─────────────────────────────────────────────────────┤
│  L1  Z-Core                  — 宪法法律层            │
│      Axioms, Intent, Law, RFC (不可变)               │
└─────────────────────────────────────────────────────┘
```

**严格依赖方向**: `Organs → Z-Microkernel → Z-Spore → Z-Core` (禁止反向)

### 11.2 基础设施

| 服务 | 端口 | 协议 | 实现 |
|------|------|------|------|
| BOS Daemon RPC | 7420 | HTTP/JSON | FastAPI (api.py) |
| Health/Metrics | 8080 | HTTP | stdlib (main.py) |
| MCP Server | 7421 | HTTP/SSE | MCP Protocol |
| DHT/P2P | 动态 | UDP | Kademlia |

### 11.3 存储架构

| 层级 | 技术 | 用途 | 保留策略 |
|------|------|------|----------|
| Hot | SQLite (WAL) | 运行时状态 (14+ DB) | 实时 |
| Hot-Vector | LanceDB | 向量语义索引 | 实时 |
| Warm | Redis (可选) | 分布式缓存/锁 | 会话级 |
| Cold | Git | 归档知识 | 永久 |

---

## 十二、D11 — 功能模块与功能点 (Functional Modules & Features)

### 12.1 功能模块清单

#### D-Execution (40+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| agent_orchestrator | Agent 选择、生成、监控 | ✅ Production |
| atomic_state_manager | PENDING/RUNNING/COMPLETED/FAILED 原子状态机 | ✅ Production |
| intent_digestor | NLP → 结构化任务转换 | ✅ Production |
| task_manager | 任务 CRUD 和生命周期 | ✅ Production |
| workflow_engine_v4 | DAG 多步骤工作流编排 | ✅ Production |
| capability_matcher | Agent ↔ Task 能力匹配 | ✅ Production |
| swarm_lifecycle_manager | 蜂群生命周期 (spawn/reap/crystallize) | ✅ Production |
| synapse_anthropic | Claude API 集成 | ✅ Production |
| synapse_ollama | 本地 Ollama 集成 | ✅ Production |
| ils_engine | 增量学习系统 | ✅ Production |
| possession_manager | 角色附身 | ✅ Production |
| worker_registry | Worker 注册发现 | ✅ Production |
| message_broker | Pub/Sub Agent 间通信 | ✅ Production |

#### D-Memory (40+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| unified_memory_api | 跨后端统一内存抽象 | ✅ Production |
| fact_graph | 轻量级知识图谱 + P2P Stimulated Sync | ✅ Production |
| core/crdt_engine | OR-Set CRDT 实现 | ✅ Production |
| embedding_engine | 向量生成与管理 | ✅ Production |
| knowledge_graph_engine | 图查询/更新引擎 | ✅ Production |
| lifecycle_engine | 遗忘曲线 + 记忆固化 | ✅ Production |
| role_memory_manager | 角色专属记忆空间 | ✅ Production |
| nks/semantic_search | 向量语义搜索 | ✅ Production |
| nks/tree_sitter_extractor | AST 级代码知识提取 | ✅ Production |

#### D-Economy (12+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| energy_ledger | SQLite EU 账本 (WAL 原子事务) | ✅ Production |
| metabolism | EU 借贷核心逻辑 | ✅ Production |
| nectar_engine | 5 因子奖励计算与分配 | ✅ Production |
| eu_monitor | EU 消耗异常检测 | ✅ Production |
| amm_controller | 自动做市商 | ✅ Production |
| quality_judge | 操作结果质量评估 (0.0-1.0) | ✅ Production |

#### D-Genesis (18+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| organ_incubator | REGISTERED→RUNNING 器官生命周期 | ✅ Production |
| crystallization_gate | 知识结晶门控 (propose/commit) | ✅ Production |
| performance_scorer | Ω 分数计算 | ✅ Production |
| archetype_writer | YAML 模板幂等写入 | ✅ Production |
| ego_engine | 自我意识引擎 | ✅ Production |
| evolution_forge | 器官版本进化 | ✅ Production |
| reinforcement_learning_engine | DQN/A3C 核心 RL | ✅ Production |
| meta_learning_engine | 迁移学习 | ✅ Production |

#### D-Immunity (25+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| rbac | 角色权限绑定 | ✅ Production |
| audit_ledger | 不可变安全事件日志 | ✅ Production |
| behavioral_fingerprint | Welford 在线均值 + Z-score 异常检测 | ✅ Production |
| metabolic_lock | 并发锁 + psutil 资源监控 | ✅ Production |
| runtime_call_tracker | 滑动窗口调用频率 (100/min 警告, 500/min 阻断) | ✅ Production |
| bayesian_updater | 贝叶斯动态威胁评分 | ✅ Production |
| causality_resonance_engine | 多步攻击链检测 | ✅ Production |
| self_healer | 安全配置漂移自动修复 | ✅ Production |
| l0_genome/interceptor | 系统调用拦截 (SACRED 路径保护) | ✅ Production |

#### D-Gateway (10+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| api_gateway | FastAPI 路由、认证、限流 | ✅ Production |
| p2p_discovery | Kademlia DHT P2P 发现 | ✅ Production |
| federation_router | 跨节点路由 + 熔断器 | ✅ Production |
| nks_mcp_bridge | NKS ↔ MCP 协议桥接 | ✅ Production |
| mcp_server | MCP 工具服务器 | ✅ Production |

#### D-Monitoring (10+ 模块)

| 模块 | 功能点 | 状态 |
|------|--------|------|
| metrics_collector | TraceContext → P50/P95/P99 | ✅ Production |
| slo_recorder | SLO 合规持久化 | ✅ Production |
| alert_router | WARNING/CRITICAL/EMERGENCY 分级 | ✅ Production |
| cognitive_trigger | CRITICAL+ → CognitiveLoop 自动事件响应 | ✅ Production |
| prometheus_bridge | 纯 Python Prometheus 注册表 | ✅ Production |

---

## 十三、D12 — 安全模型 (Security Model)

### 13.1 威胁等级体系

| 等级 | 名称 | 响应动作 | 实现 |
|------|------|----------|------|
| TL0 | Info | 日志记录 | violation_logger |
| TL1 | Low | 日志 + 通知 | alert_manager |
| TL2 | Medium | 自动隔离到 quarantine/ | security_manager |
| TL3 | High | Devil Audit Gate 审批 | devil_audit_gate |
| TL4 | Critical | 触发 Safe Mode | rule_engine |
| TL5 | Fatal | 紧急停止 + Safe Mode | interceptor |

### 13.2 防御纵深

```
第 1 层: BaseMembrane 沙箱 (所有 Organ)
第 2 层: RolePolicyGate (Daemon RPC 入口)
第 3 层: RBAC 权限检查 (D-Immunity)
第 4 层: 行为指纹 (Z-score 异常检测, 3σ 触发冻结)
第 5 层: 调用频率限制 (滑动窗口)
第 6 层: 贝叶斯威胁评分 (动态)
第 7 层: 因果共振引擎 (多步攻击链检测)
第 8 层: L0 基因组拦截器 (SACRED 路径保护)
```

---

## 十四、D13 — 协议与状态机 (Protocols & State Machines)

### 14.1 通信协议

| 协议 | 用途 | 格式 | 层级 |
|------|------|------|------|
| BOS-URI | 跨域资源寻址 | `bos://[node/]domain/resource[/action]` | Z-Microkernel |
| Synapse MessageEnvelope | Agent 间消息 | JSON (id, source, target, type, payload, eu_budget) | Z-Spore |
| A2A Protocol | Agent-to-Agent | 基于 Synapse | Z-Spore |
| HTTP-RPC | Daemon API | REST/JSON on :7420 | Infrastructure |
| Kademlia DHT | P2P 节点发现 | UDP (Ping, Store, Find_Node, SYNC_FACTS) | D-Gateway |
| MCP | 外部工具集成 | HTTP/SSE on :7421 | D-Gateway |
| CRDT Sync | 分布式知识合并 | OR-Set / LWW-Element-Set | D-Memory |
| Stimulated Sync | P2P 事实同步 | 基于 DHT 广播 | D-Memory + D-Gateway |

### 14.2 关键状态机汇总

| 状态机 | 状态数 | 关键转换 | 所在模块 |
|--------|--------|----------|----------|
| WorkerState | 6 | SPORE→HATCHING→ACTIVE→STARVING→CRYSTALLIZING→REAPED | swarm.py |
| TaskState | 5 | PENDING→RUNNING→COMPLETED/FAILED/CANCELLED | atomic_state_manager.py |
| PossessionState | 4 | IDLE→POSSESSED→EVICTED/EXPIRED | possession.py |
| OrganState | 5 | REGISTERED→INITIALIZING→RUNNING→FAILED/DISPOSED | organ_incubator.py |
| ProposalState | 5 | pending→approved/denied/timed_out/expired | decision_state_machine.py |
| RFCState | 3 | pending→approved/denied | rfc_pipeline.py |
| CircuitState | 3 | CLOSED→OPEN→HALF_OPEN | federation_router.py |
| SynapseStatus | 3+ | REGISTERED→ACTIVE→OFFLINE | synapse/registry.py |
| ADRState | 4 | DRAFT→REVIEW→DECIDED→SUPERSEDED | GovernanceContract |
| AlertLevel | 3 | WARNING→CRITICAL→EMERGENCY | alert_router.py |

---

## 十五、D14 — 技术领域与数据模型 (Technical Domains & Data Models)

### 15.1 核心数据模型

| 模型 | 类型 | 关键字段 | 所在模块 |
|------|------|----------|----------|
| WorkerHandle | dataclass | worker_id, spore_id, pid, state, eu_budget, capabilities | swarm.py |
| WorkerBundle | dataclass | handle, task_results[], total_eu, nectar_earned | swarm.py |
| TaskResult | dataclass | task_id, success, output, eu_consumed, quality_score | swarm.py |
| CrystalProposal | dataclass | proposal_id, omega_score, approved, target_path, fingerprint | swarm.py |
| MetabolicReport | dataclass | worker_id, eu_budget/consumed/remaining, eu_rate, ttl | swarm.py |
| MessageEnvelope | dataclass | id, source, target, type, payload, context_hash, eu_budget, ttl | synapse.py |
| AgentCard | dataclass | agent_id, capabilities, status | synapse.py |
| Permission | dataclass | name, resource, actions, expires_at | role.py |
| PossessionSession | dataclass | session_id, role_id, soul_data, state, ttl | possession.py |
| AgentRole | dataclass | role_id, persona, capabilities, constraints, eu_budget | role_registry.py |
| PluginMetadata | dataclass | name, version, capabilities, eu_cost, requires_network | plugin_interface.py |
| Tenant | dataclass | tenant_id, eu_quota, eu_used, reset_interval | tenant.py |
| BosError | dataclass | code, message, severity, domain, trace_id, context | structured_errors.py |
| BOSUri | dataclass | scheme, domain, resource, action, query, trace_id | bos_uri.py |
| TraceContext | dataclass | trace_id, spans[], root_span | trace_context.py |
| AuditEvent | dataclass | event_id, principal_id, action, resource, outcome | audit_log.py |

### 15.2 技术栈

| 领域 | 技术 | 用途 |
|------|------|------|
| 运行时 | Python ≥ 3.13 | 主语言 |
| Web 框架 | FastAPI ≥ 0.130 | HTTP API |
| 向量数据库 | LanceDB ≥ 0.5 | 语义搜索 |
| 嵌入模型 | sentence-transformers | 向量生成 |
| NLP | transformers ≥ 4.30 | 文本处理 |
| 代码解析 | tree-sitter | AST 分析 |
| 验证 | jsonschema, Pydantic | 数据校验 |
| 监控 | psutil, Prometheus (纯 Python) | 系统监控 |
| P2P | Kademlia DHT (自实现) | 节点发现 |
| 外部工具 | MCP (Model Context Protocol) | 工具集成 |
| LLM | Anthropic Claude, Ollama, OpenAI | 推理引擎 |
| 存储 | SQLite (WAL), Redis (可选), Git | 持久化 |
| 测试 | pytest, Hypothesis | 测试框架 |
| 代码质量 | ruff | Lint |

### 15.3 数据库清单 (14+ SQLite)

| 数据库 | 路径 | 领域 |
|--------|------|------|
| microkernel.db | data/db/core/ | Z-Microkernel |
| cognitive.db | data/db/core/ | 认知循环 |
| performance.db | data/db/core/ | 性能指标 |
| sessions.db | data/db/core/ | Worker 会话 |
| discovery.db | data/db/core/ | 节点发现 |
| registry.db | data/db/core/ | 资源注册 |
| reputation.db | data/db/core/ | Worker 声誉 |
| resource_locks.db | data/db/core/ | 资源锁 |
| violations.db | data/db/organs/immunity/ | 安全违规 |
| traces.db | data/db/organs/immunity/ | 分布式追踪 |
| metabolic.db | data/db/organs/economy/ | EU 代谢 |
| metrics.db | data/db/organs/monitoring/ | P50/P95/P99 |
| slo.db | data/db/organs/monitoring/ | SLO 合规 |
| alerts.db | data/db/organs/monitoring/ | 告警抑制 |
| messages.db | data/ | 消息队列 |

---

## 十六、综合网状关系图 (Network Topology)

```mermaid
graph TB
    subgraph "D1 愿景宪法"
        SOUL[SOUL.md S0-S9]
    end
    
    subgraph "D2 治理法律"
        AXIOM[17 条 L0 公理]
        RFC[RFC Pipeline]
        ADR[ADR 决策]
    end
    
    subgraph "D3 价值目标"
        SURVIVE[生存: 99.5%]
        TRUTH[真理: 知识增长]
        EVOLVE[进化: Ω 分数]
    end
    
    subgraph "D5 角色身份"
        PRIME[@Prime]
        ROLES[10 种角色]
        EXTERNAL[外部用户]
    end
    
    subgraph "D9 经济模型"
        EU[EU 能量]
        NECTAR[Nectar 奖励]
        TAX[代谢税收]
    end
    
    subgraph "D10 系统架构"
        CORE_L[Z-Core L1]
        SPORE_L[Z-Spore L2]
        MK_L[Z-Microkernel L3]
    end
    
    subgraph "D4 领域 (L5 Organs)"
        D_EXE[D-Execution]
        D_MEM[D-Memory]
        D_ECO[D-Economy]
        D_GEN[D-Genesis]
        D_IMM[D-Immunity]
        D_GW[D-Gateway]
        D_MON[D-Monitoring]
        D_LOG[D-Logos]
        D_EXC[D-Excretion]
    end
    
    subgraph "D12 安全模型"
        TL[TL0-TL5]
        MEMBRANE[BaseMembrane]
        RBAC_S[RBAC]
    end
    
    subgraph "D13 协议"
        URI[BOS-URI]
        SYN[Synapse]
        DHT_P[Kademlia DHT]
        MCP_P[MCP]
    end
    
    %% 关系
    SOUL --> AXIOM & SURVIVE & TRUTH & EVOLVE
    AXIOM --> RFC & MEMBRANE & TL
    PRIME --> ROLES --> D_EXE
    EU --> TAX --> MEMBRANE
    NECTAR --> D_ECO
    
    CORE_L --> SPORE_L --> MK_L
    MK_L --> D_EXE & D_MEM & D_ECO & D_GEN & D_IMM & D_GW & D_MON & D_LOG & D_EXC
    
    URI --> MK_L
    SYN --> D_EXE
    DHT_P --> D_GW
    MCP_P --> D_GW
    
    D_EXE --> D_MEM & D_ECO & D_GEN & D_IMM
    D_GW --> D_EXE & D_MEM & D_IMM
    D_MON --> D_IMM
    D_LOG --> D_MEM
    D_EXC --> D_MEM & D_ECO
    
    MEMBRANE --> D_EXE & D_MEM & D_ECO & D_GEN & D_IMM & D_GW & D_MON & D_LOG & D_EXC
    RBAC_S --> D_IMM
    TL --> D_IMM
    
    EVOLVE --> D_GEN
    TRUTH --> D_MEM
```

---

## 十七、差距分析 (Gap Analysis)

### 17.1 代码 vs 架构设计 差距

| 维度 | 现状 | 差距 | 优先级 |
|------|------|------|--------|
| D-Governance 域 | 文档中提及但代码中未发现独立 D-Governance 域 | 治理逻辑分散在 Z-Core/L2-Law 和 conductor/ | 🟡 中 |
| D-Cognition 域 | 文档中提及但代码中未发现独立 D-Cognition 域 | 认知循环逻辑分散在 D-Execution 和 conductor/ | 🟡 中 |
| 联邦功能 | federation.enabled: false (默认关闭) | P2P 功能就绪但未在生产启用 | 🟢 低 |
| 插件生态 | 仅 3 个插件 (Calculator, File Reader, Web Search) | 插件生态尚不丰富 | 🟡 中 |
| RL 训练 | 引擎就绪但训练数据/基线不明确 | 需要定义评估 benchmark | 🟡 中 |
| 多模态 | 嵌入引擎支持文本，图像/音频未见实现 | 多模态知识提取受限 | 🟢 低 |
| 分布式事务 | 跨域操作无 saga/2PC | 复杂跨域操作可能不一致 | 🔴 高 |

### 17.2 本体模型覆盖度

| 维度 | 代码覆盖 | 文档覆盖 | 测试覆盖 |
|------|----------|----------|----------|
| D1 愿景宪法 | ✅ SOUL.md | ✅ 完整 | N/A |
| D2 治理法律 | ✅ Z-Core, RFC | ✅ 完整 | ✅ 3 合约测试 |
| D3 价值目标 | ⚠️ 隐含在代码中 | ⚠️ 分散 | N/A |
| D4 领域边界 | ✅ 9 域 + 3 核 | ✅ 完整 | ✅ 716 文件 |
| D5 角色身份 | ✅ 10 角色 YAML | ✅ 完整 | ✅ |
| D6 权责模型 | ✅ RBAC + Permission | ✅ 完整 | ✅ |
| D7 业务场景 | ⚠️ 隐含在 demos/ | ⚠️ 需要补充 | ✅ 16+ demos |
| D8 业务流程 | ✅ 状态机 + 编排 | ✅ 架构文档 | ✅ |
| D9 经济模型 | ✅ EU + Nectar | ✅ 完整 | ✅ |
| D10 系统架构 | ✅ 4 层 | ✅ 18+ 文档 | ✅ |
| D11 功能模块 | ✅ 200+ 模块 | ✅ AGENTS.md × 31 | ✅ 9219+ tests |
| D12 安全模型 | ✅ TL0-TL5 | ✅ 完整 | ✅ 12 chaos |
| D13 协议状态机 | ✅ 10+ 状态机 | ✅ 完整 | ✅ |
| D14 技术模型 | ✅ 16+ dataclass | ✅ API 参考 | ✅ |

---

## 十八、结论与建议

### 18.1 项目成熟度评估

**SharedBrain B-OS 是一个高度成熟的系统**：
- 📊 **9219+ 单元测试**，82 集成测试，12 混沌测试
- 📝 **31 个 AGENTS.md** 导航文件，18+ 架构文档
- 🧬 **14+ SQLite 数据库**，完整的持久化体系
- 🔒 **8 层安全纵深**，TL0-TL5 威胁响应
- 💰 **完整经济闭环**：EU → Tax → Reward → Conservation
- 🧠 **10 种专业角色** + Possession 附身机制
- 🐝 **蜂群编排** + Crystallization 结晶管道 (刚激活)

### 18.2 推荐的本体网络维护方式

1. **本文档作为项目本体的 Single Source of Truth**
2. 每个大版本更新时同步更新本体映射
3. 新增领域/角色/协议时先在本体中定义，再编码实现
4. 使用本体差距分析指导下一阶段开发重点

### 18.3 下一步建议

1. **补充 D-Governance 独立域**：将分散的治理逻辑收归
2. **补充 D-Cognition 独立域**：认知循环独立化
3. **完善业务场景文档**：将 12 个 BS-xx 场景形式化
4. **启用联邦功能**：测试 P2P 知识同步
5. **扩展插件生态**：增加更多实用插件
6. **跨域事务机制**：引入 Saga 模式处理分布式一致性
