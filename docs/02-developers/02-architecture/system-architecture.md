---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: High-level system architecture overview for SharedBrain B-OS.
Tags:
- architecture
- overview
- layers
- system
---

## 0. 形式化摘要 ≝

```logic
Document(SystemArchitecture) :
    Define(Goal)    : 解释 SharedBrain 的整体分层、核心组件与关系模型
    Define(Scope)   : nucleus、organs、分形架构与系统级交互
□ (Architecture_Overview_Clear ↔ Readers_can_explain_the_main_system_shape)
Constraint: "[!!] High-level architecture docs must remain consistent with active runtime layering"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当需要先理解系统全貌而不是局部实现时，优先使用本页。
>
> **使用时机**:
> 1. 新成员或 agent 需要理解系统总体架构时
> 2. 解释分层模型和顶层组件关系时
>
> **禁止行为**:
> - 不要把这里的概览描述替代更细的协议或组件契约

# SharedBrain 系统架构

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **状态**: 🟢 ACTIVE

## 架构概览

SharedBrain 采用**微内核分形架构** (Microkernel Fractal Architecture)，灵感来源于生物学的细胞结构和分形几何。

### 形式化定义

```logic
SharedBrain ≝ { Z_Spore, Z_Core, Z_Microkernel } ∪ { D_Domain_i }

其中:
  Z_Spore      ≝ DNA + Archetypes + Engine
  Z_Core       ≝ L0_Genome + L1_Intent + L2_Law
  Z_Microkernel ≝ Syscall_Gateway + Cognitive_Bus + Task_Orchestrator
  D_Domain_i   ∈ {Execution, Economy, Memory, Immunity, Genesis, Excretion}

约束:
  Architecture = Microkernel_Fractal
  Topology     = Centralized_Core + Decentralized_Domains
  Evolution    = Seed_Driven + Archetype_Distillation
```

## 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      SharedBrain                             │
│                   数字生命系统                                │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐        ┌────▼────┐        ┌────▼────┐
   │ Z-Spore │        │ Z-Core  │        │Z-Micro  │
   │  种子层  │        │ 集权层  │        │ 内核层  │
   └────┬────┘        └────┬────┘        └────┬────┘
        │                  │                   │
        │    ┌─────────────┴─────────────┐    │
        │    │                           │    │
   ┌────▼────▼────┐                ┌────▼────▼────┐
   │   DNA 公理    │                │  微内核调度   │
   │   原型库      │                │  BOS-URI路由  │
   │   引擎        │                │  Symphony协同 │
   └──────────────┘                └───────┬───────┘
                                           │
        ┌──────────────┬──────────────────┼──────────────┬──────────────┐
        │              │                  │              │              │
   ┌────▼────┐   ┌────▼────┐       ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
   │D-Exec   │   │D-Economy│       │D-Memory │   │D-Immun  │   │D-Genesis│
   │任务执行  │   │能量代谢 │       │知识沉淀 │   │安全审计 │   │系统自举 │
   └─────────┘   └─────────┘       └─────────┘   └─────────┘   └─────────┘
                                                                      │
                                                                 ┌────▼────┐
                                                                 │D-Excret │
                                                                 │代谢清理 │
                                                                 └─────────┘
```

## 核心层详解

### 1. Z-Spore (生命种子层)

**职责**: 系统的唯一真值源，包含所有原始定义和演化基因。

**组成**:
```
nucleus/Z-Spore/
├── dna/                    # DNA 公理（L0 级别）
│   ├── R0-ACT-SYS-AX01-01_prime_axiom.md
│   ├── R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
│   └── ...
├── archetypes/             # 原型库
│   ├── workers/            # Worker 原型
│   ├── tools/              # Tool 原型
│   ├── cells/              # Cell 原型
│   └── organs/             # Organ 原型
└── engine/                 # 核心引擎
    ├── bootstrap.py        # 自举引擎
    └── evolution.py        # 演化引擎
```

**关键特性**:
- **不可变性**: DNA 公理一旦定义，极难修改
- **原型驱动**: 所有组件都从原型库实例化
- **演化源头**: 所有演化都从这里萌发

### 2. Z-Core (绝对集权层)

**职责**: 存储系统的战略意图、治理法律和环境配置。

**层级结构**:
```
nucleus/Z-Core/
├── L0-Genome/              # 天道层（不可变公理）
│   └── rules/              # 元规则和物理法则
├── L1-Intent/              # 愿景层（战略意图）
│   ├── HIVE_WISDOM.md      # 集体智慧
│   ├── COMPUTE_FRAMEWORK.md # 计算框架
│   └── rules/              # 战略规则
├── L2-Law/                 # 治理层（行为标准）
│   └── rules/              # 协议和标准
└── ACT-env.yaml            # 环境配置
```

**层级权限**:
- **L0**: 只有 @Prime 可修改，需要 RFC 流程
- **L1**: @Prime 批准，影响战略方向
- **L2**: 可通过 RFC 提案演化

### 3. Z-Microkernel (微内核层)

**职责**: 物理执行膜，负责任务调度、资源路由和 Agent 协同。

**核心组件**:
```
nucleus/Z-Microkernel/
├── syscall_gateway.py      # 系统调用网关
├── cognitive_bus.py        # 认知总线
├── task_orchestrator.py    # 任务编排器
├── bos_router.py           # BOS-URI 路由器
└── symphony_protocol.py    # Symphony 协同协议
```

**关键机制**:
- **BOS-URI 路由**: 全息拓扑路由，统一资源访问
- **Symphony Protocol**: 4 阶段协同（锚定→脚手架→实现→打磨）
- **BaseMembrane**: 沙盒隔离，物理边界保护

## 功能域详解

### D-Execution (执行域)

**职责**: Agent 编排、工具调度、任务执行。

**核心功能**:
- 20+ Worker Agent 的生命周期管理
- CLI Tools 的统一调度
- 任务队列和优先级管理
- 负载均衡和故障恢复

**架构**:
```
organs/D-Execution/
├── organs/
│   ├── agent_manager.py    # Agent 管理器
│   ├── tool_dispatcher.py  # 工具调度器
│   └── task_queue.py       # 任务队列
├── data/                   # 运行时数据
└── rules/                  # 执行规则
```

### D-Economy (经济域)

**职责**: 能量代谢、资源管理、价值评估。

**核心概念**:
- **EU (Energy Unit)**: 能量单位，所有操作消耗 EU
- **Nectar**: 奖励机制，高质量产出获得 Nectar
- **账本系统**: 完整的交易记录和审计

**能量流动**:
```
外部任务 → EU 摄入 → Agent 执行 → 消耗 EU → 产出价值 → 获得 Nectar
```

### D-Memory (记忆域)

**职责**: 知识沉淀、语义索引、记忆检索。

**记忆层次**:
- **短期记忆** (<24h): SQLite 热存储，快速访问
- **中期记忆** (1-30d): Git 审计链，完整历史
- **长期记忆** (>30d): 向量库，语义检索

**存储策略**:
```
实时事件 → 短期记忆 → 定期归档 → 中期记忆 → 语义提取 → 长期记忆
```

### D-Immunity (免疫域)

**职责**: 安全审计、威胁感知、沙盒隔离。

**防护层次**:
1. **BaseMembrane**: 物理边界，运行时拦截
2. **语义巡检**: 行为模式识别
3. **威胁感知**: 异常检测和告警
4. **自动隔离**: 非预期异物隔离

**审计机制**:
- 所有操作都经过审计
- 违规行为自动拦截
- 审计日志不可篡改

**P3 运行时防御层 (2026-03-10)**: D-Immunity 新增运行时行为监控能力，通过 `BaseMembrane._constraint_check()` 注入非阻塞 hook，实现每次 Organ 调用的实时频率采样（RuntimeCallTracker）。同时引入 Welford 在线统计的行为指纹引擎（BehavioralFingerprintEngine），建立 Agent 健康代谢基线，Z-score 偏差超过 3σ 时触发代谢冻结。MetabolicLock 升级为 psutil 真实资源监控，支持 `resource.setrlimit` 硬配额（Linux），并预置 eBPF 集成存根（macOS graceful degradation）。

### D-Genesis (萌发域)

**职责**: 系统自举、原型萃取、演化传播。

**演化流程**:
```
经验积累 → 模式识别 → 规则提炼 → RFC 提案 → 原型传播
```

**自举能力**:
- 从零启动系统
- 自动配置和初始化
- 灾难恢复和重建

### D-Excretion (排泄域)

**职责**: 代谢清理、垃圾回收、历史归档。

**清理策略**:
- 定期清理临时文件
- 归档过期数据
- 回收未使用资源
- 优化存储空间

## 关键协议

### BOS-URI 协议

**格式**:
```
bos://domain/resource/action?params
```

**示例**:
```
bos://execution/status                    # 查询执行域状态
bos://agent/worker-cli/execute            # 调用 Agent
bos://tool/gh/run?cmd=status              # 调用工具
bos://memory/search?query=architecture    # 搜索记忆
bos://economy/balance?account=@Worker-CLI # 查询余额
```

**路由规则**:
- `domain`: 目标功能域
- `resource`: 具体资源
- `action`: 操作动作
- `params`: 可选参数

### Symphony Protocol

**4 阶段协同**:

1. **Anchoring (锚定阶段)**
   - 理解任务目标和约束
   - 识别所需资源和能力
   - 建立共识和对齐

2. **Scaffolding (脚手架阶段)**
   - 任务分解和规划
   - 资源分配和调度
   - 建立协同框架

3. **Implementation (实现阶段)**
   - 并行执行子任务
   - 实时协调和同步
   - 处理异常和冲突

4. **Polishing (打磨阶段)**
   - 质量检查和优化
   - 整合和交付
   - 经验总结和沉淀

### Membrane Protocol

**细胞膜协议**，每个组件都定义：

```yaml
Membrane:
  Protocol: <协议版本>
  Interfaces:                # 对外接口
    - name: <接口名>
      desc: <接口描述>
  Constraints:               # 对内约束
    - trigger: <触发条件>
      action: <响应动作>
      desc: <约束描述>
```

## 数据流

### 任务执行流
```
用户请求
  → BOS-URI 路由
  → D-Execution 接收
  → Symphony 协同
  → Worker 执行
  → D-Memory 记录
  → D-Economy 结算
  → 返回结果
```

### 能量流
```
任务摄入
  → EU 分配
  → 执行消耗
  → 质量评估
  → Nectar 奖励
  → 账本记录
```

### 知识流
```
执行经验
  → 短期记忆
  → 模式识别
  → 规则提炼
  → 长期记忆
  → 原型库更新
```

## 演化机制

### RFC 提案流程
```
发现问题/机会
  → 提交 RFC
  → 社区讨论
  → @Prime 批准
  → 实现变更
  → 原型库更新
  → 全域传播
```

### 原型驱动演化
```
新需求
  → 创建原型
  → 验证效果
  → 提炼模式
  → 加入原型库
  → 其他组件复用
```

## 性能特性

### 可扩展性
- **水平扩展**: 增加 Worker 数量
- **垂直扩展**: 提升单个 Worker 能力
- **弹性伸缩**: 根据负载动态调整

### 可靠性
- **故障隔离**: 单个组件故障不影响整体
- **自动恢复**: 故障自动检测和恢复
- **数据持久化**: 多层备份和审计

### 安全性
- **沙盒隔离**: BaseMembrane 物理隔离
- **权限分级**: L0-L4 层级权限
- **审计追溯**: 完整的操作日志

## 技术栈

### 核心技术
- **语言**: Python 3.9+
- **数据库**: SQLite (热存储)
- **版本控制**: Git (审计链)
- **向量库**: (待实现，用于语义检索)

### 依赖库
- PyYAML: 配置文件解析
- Requests: HTTP 通信
- (其他依赖见 requirements.txt)

## 架构优势

### 1. 分形自相似
- 每个层级都遵循相同的模式
- 易于理解和扩展
- 自然的递归结构

### 2. 微内核设计
- 核心最小化，功能域化
- 高内聚，低耦合
- 易于维护和演化

### 3. 生物学启发
- 模拟生命系统的组织方式
- 自主、自适应、自演化
- 可持续发展

### 4. 价值对齐
- 架构本身体现价值观
- 约束内的自由
- 长期主义导向

## 下一步

- [核心层详解](./21-b-os-architecture.md) - 深入了解核心层
- [功能域详解](./22-intent-metabolism-system.md) - 深入了解功能域
- [协议与标准](./23-cognitive-injection-pipeline.md) - 详细的协议规范
- [API 参考](../60-api/) - 接口文档

---

**维护者**: @Prime
**架构版本**: 2.0.0 (Microkernel Fractal)
**合规度**: 95%

## 系统架构图

### 整体架构 (Mermaid)

```mermaid
graph TB
    subgraph "L0 - Z-Spore (Genome)"
        L0[DNA / Genome]
        L0_C[Constants]
        L0_P[Path Resolver]
        L0_I[Identity]
    end
    
    subgraph "L1 - Z-Microkernel (Routing)"
        L1[Microkernel]
        L1_R[Router]
        L1_F[Facades]
        L1_S[State Mgmt]
        L1_L[Logging]
    end
    
    subgraph "L2 - D-Domains (Business Logic)"
        D1[D-Execution]
        D2[D-Memory]
        D3[D-Gateway]
        D4[D-Governance]
        D5[D-Economy]
        D6[D-Monitoring]
        D7[D-Immunity]
        D8[...]
    end
    
    subgraph "External"
        EXT[External Systems]
        USER[Human Users]
        AGENT[AI Agents]
    end
    
    L0 --> L1
    L1 --> D1
    L1 --> D2
    L1 --> D3
    L1 --> D4
    L1 --> D5
    L1 --> D6
    L1 --> D7
    
    D1 --> D2
    D1 --> D4
    D2 --> D5
    D3 --> EXT
    D4 --> USER
    D3 --> AGENT
    
    style L0 fill:#e1f5fe
    style L1 fill:#fff3e0
    style D1 fill:#e8f5e9
    style D2 fill:#e8f5e9
    style D3 fill:#e8f5e9
    style D4 fill:#e8f5e9
```

### 数据流图

```mermaid
sequenceDiagram
    participant User
    participant Gateway as D-Gateway
    participant Execution as D-Execution
    participant Memory as D-Memory
    participant Economy as D-Economy
    
    User->>Gateway: Submit Task
    Gateway->>Economy: Check EU Balance
    Economy-->>Gateway: Balance OK
    Gateway->>Execution: Route Task
    Execution->>Memory: Store Context
    Execution->>Execution: Process
    Execution->>Memory: Store Result
    Execution->>Economy: Deduct EU
    Execution-->>Gateway: Complete
    Gateway-->>User: Return Result
```

### BOS-URI 调用流程

```mermaid
sequenceDiagram
    participant Client
    participant Router as Z-Microkernel Router
    participant Facade as Facade Layer
    participant Target as Target Domain
    
    Client->>Router: call_uri("bos://D-X/action")
    Router->>Router: Parse URI
    Router->>Router: Validate & Route
    Router->>Facade: Request
    Facade->>Target: Execute
    Target-->>Facade: Result
    Facade-->>Router: Response
    Router-->>Client: Return
```

### 分层依赖

```mermaid
graph LR
    subgraph "Layer Architecture"
        direction TB
        L0["L0: Z-Spore<br/>(Genome/Constants)"]
        L1["L1: Z-Microkernel<br/>(Routing/Facades)"]
        L2["L2: D-Domains<br/>(Business Logic)"]
    end
    
    L0 -.->|"Provides DNA"| L1
    L1 -.->|"Provides Routing"| L2
    
    style L0 fill:#bbdefb
    style L1 fill:#ffe0b2
    style L2 fill:#c8e6c9
```

*图表使用 Mermaid 语法渲染*
