---
Type: Document
Status: ACTIVE
Layer: L2
Authority: nucleus/Z-Core/L2-Law/
Owner: '@Prime'
Created: 2026-03-07
Version: 1.0.0
Summary: SharedBrain B-OS 技术蓝图 — 当前架构分析与演进路径
---

# SharedBrain B-OS — 技术蓝图 (Technical Blueprint)

> **版本**: v5.4.1 (Epoch Beta · Phase: Immune & Dreaming)  
> **更新**: 2026-03-07  
> **受众**: 核心工程师、架构委员会、技术顾问

---

## 1. 架构总览

### 1.1 设计哲学与核心原则

SharedBrain B-OS 不是一个传统的多智能体框架，而是一个**数字生命体操作系统**。其核心哲学来自生物学隐喻：每个运算单元都是有生命的，资源消耗类比新陈代谢，安全隔离类比免疫系统，知识流通类比神经突触。这一哲学直接决定了所有技术选型。

**四大设计原则**（均已实施，来源：`docs/20-architecture/21-b-os-architecture.md`）：

| 原则 | 内容 | 强制级别 | 实现位置 |
|------|------|----------|----------|
| **Soft Coding Axiom** | 零硬编码路径，所有路径通过 `EnvResolver` 解析 | `[!!]` 必须 | `nucleus/Z-Spore/init/env_resolver.py` |
| **SSOT (Single Source of Truth)** | 代码存于 `nucleus/Z-Spore/`，经符号链接映射至消费者 | `[!!]` 必须 | 全仓库符号链接拓扑 |
| **Thread-Safe State Management** | 所有共享状态通过 `_SandboxManager` + `RWLock` 保护 | `[!]` 重要 | `nucleus/Z-Spore/init/base_membrane.py` |
| **Materialization Axiom** | 所有操作必须产生可观测输出，不允许副作用黑洞 | `[!]` 重要 | `organs/D-Execution/organs/result_aggregator.py` |

**角色-Worker 解耦哲学**（来源：`docs/20-architecture/33-role-worker-decoupling.md`）：

> "角色是永恒的身份实体，Worker 是可替换的执行载体。"

类比人类：意识的连续性不依赖特定神经元，而依赖记忆与人格连续性。数字生命同理——`@Prime`、`@Sisyphus` 等角色应跨 Worker 实例持久存在，其记忆在 `D-Memory` 中积累，而非绑定于某次进程运行。

### 1.2 当前架构层级图

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         SharedBrain B-OS v5.4.1                          │
├──────────────────────────────────────────────────────────────────────────┤
│  CLI Layer (bin/)                                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐ │
│  │  bos_cli/: possess │ task │ swarm │ results │ mcp                   │ │
│  │  bos_daemon/: long-running HTTP daemon (port 7420)                  │ │
│  └─────────────────────────────────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────────────────┤
│  Nucleus (Constitutional Layer)                                           │
│  ┌──────────────────┐ ┌─────────────────┐ ┌──────────────────────────┐  │
│  │   Z-Core (L0-L2) │ │   Z-Microkernel  │ │      Z-Spore             │  │
│  │  Genome/Intent/  │ │  URI Router      │ │  DNA Archetypes          │  │
│  │  Law axioms      │ │  Cognitive Bus   │ │  BaseMembrane            │  │
│  │  @Prime authority│ │  Task Orchestr.  │ │  EnvResolver / SSOT      │  │
│  └──────────────────┘ └─────────────────┘ └──────────────────────────┘  │
├──────────────────────────────────────────────────────────────────────────┤
│  Organs Layer (Seven Domain Subsystems)                                   │
│  ┌────────────────┐ ┌──────────────┐ ┌─────────────┐ ┌───────────────┐  │
│  │  D-Execution   │ │  D-Economy   │ │  D-Memory   │ │  D-Immunity   │  │
│  │  Hatcher       │ │  NectarEngine│ │  HoloMemory │ │  BaseMembrane │  │
│  │  SwarmLifecycle│ │  EnergyLedger│ │  FactGraph  │ │  AnomalyDet.  │  │
│  │  IntentClassif.│ │  EUMonitor   │ │  NKS/Vector │ │  RuleMatrix   │  │
│  │  ResultAggregr.│ │  QualityJudge│ │             │ │               │  │
│  └────────────────┘ └──────────────┘ └─────────────┘ └───────────────┘  │
│  ┌────────────────┐ ┌──────────────┐ ┌─────────────┐                    │
│  │  D-Genesis     │ │  D-Excretion │ │  D-Gateway  │                    │
│  │  CrystalGate   │ │  LogArchive  │ │  MCPServer  │                    │
│  │  ArchetypeEvol.│ │  GC Engine   │ │  MCPClient  │                    │
│  │                │ │              │ │  KnowledgeInj│                   │
│  │                │ │              │ │  HoloMemInj. │                   │
│  └────────────────┘ └──────────────┘ └─────────────┘                    │
├──────────────────────────────────────────────────────────────────────────┤
│  External Worker Processes                                                │
│  [Claude Code / CLI Agents]  [Internal Thread Workers]  [Future: HTTP]   │
│          ↑ BOS_CONTEXT_FILE         ↑ direct call              ↑ stub    │
│          └──────────────────────────┴─────────── MCP port:7433 ──────┘   │
└──────────────────────────────────────────────────────────────────────────┘
```

### 1.3 关键数据流图

以下为从 `bos possess` 到最终结果聚合的完整数据流：

```mermaid
sequenceDiagram
    participant CLI as bos_cli (CLI)
    participant PM as PossessionManager<br/>(D-Gateway)
    participant IC as IntentClassifier<br/>(D-Execution)
    participant SLM as SwarmLifecycleManager<br/>(D-Execution)
    participant H as Hatcher<br/>(D-Execution)
    participant KI as KnowledgeInjector<br/>(D-Gateway)
    participant HMI as HoloMemoryInjector<br/>(D-Gateway)
    participant W as Worker Process<br/>(Claude Code / Thread)
    participant MCP as MCPServerManager<br/>(D-Gateway, port 7433)
    participant RA as ResultAggregator<br/>(D-Execution)
    participant NE as NectarEngine<br/>(D-Economy)

    CLI->>PM: bos possess roles/soul.yaml
    PM->>PM: 加载 WorkerContext + WorkerIdentity
    PM->>IC: classify(intent_text)
    IC-->>PM: ComplexityLevel + suggested_swarm_size + roles

    PM->>KI: inject_knowledge(role_id, task)
    KI-->>PM: KnowledgeSlice[]
    PM->>HMI: inject_memory(role_id, task)
    HMI-->>PM: MemorySlice[]

    PM->>SLM: spawn_swarm(spore_id, eu_budget)
    SLM->>H: hatch(spore, task_payload, context)
    H->>W: subprocess/thread + env vars<br/>(BOS_WORKER_ID, BOS_ROLE_ID, BOS_TASK_ID)<br/>+ .bos_worker_context.json

    W->>MCP: HTTP POST /mcp {method: "get_task_info"}
    MCP-->>W: TaskInfo payload
    W->>W: 执行任务
    W->>MCP: HTTP POST /mcp {method: "post_result", TaskResult}
    MCP->>RA: ResultBus.publish(TaskResult)

    RA->>RA: aggregate() → AggregatedReport
    RA->>NE: calculate_reward(quality, complexity, timeliness, efficiency)
    NE-->>RA: nectar_amount (5-factor formula)
    RA-->>CLI: markdown_report + metrics
```

---

## 2. 当前实现状态分析

### 2.1 已实现组件清单

| 组件 | 所在模块 | 成熟度 | 说明 |
|------|----------|--------|------|
| **Z-Core (L0/L1/L2)** | `nucleus/Z-Core/` | 85% | 宪法层完整，L2 Law 执行部分待完善 |
| **Z-Microkernel** | `nucleus/Z-Microkernel/` | 80% | URI 路由、Cognitive Bus 稳定；Task Orchestrator 部分完成 |
| **Z-Spore / BaseMembrane** | `nucleus/Z-Spore/` | 75% | RWLock 沙箱、审计缓存完整；能力配额执行尚在测试 |
| **EnvResolver (SSOT)** | `nucleus/Z-Spore/init/env_resolver.py` | 90% | 软编码原则完整实施 |
| **IntentClassifier** | `organs/D-Execution/organs/intent_classifier.py` | 70% | 77关键词启发式完整；LLM 增强接口已留但未接入 |
| **Hatcher** | `organs/D-Execution/organs/engine/hatcher.py` | 80% | 三类 Handler (cli_subprocess / internal_thread / agent_cli) 完整 |
| **SwarmLifecycleManager** | `organs/D-Execution/` | 65% | 内存态管理完整；重启后状态丢失（无持久化） |
| **ResultAggregator** | `organs/D-Execution/organs/result_aggregator.py` | 85% | AggregatedReport + markdown 合成完整 |
| **ResultBus** | `organs/D-Execution/` | 80% | Thread-safe singleton；无流式推送 |
| **MCPServerManager** | `organs/D-Gateway/organs/mcp_server.py` | 75% | 4工具 JSON-RPC 2.0 完整；单节点，无集群 |
| **MCPClient** | `organs/D-Gateway/` | 80% | HTTP 客户端；retry 逻辑完整 |
| **WorkerContext / WorkerIdentity** | `nucleus/interfaces/worker_context.py` | 85% | 文件序列化/反序列化完整 |
| **KnowledgeInjector** | `organs/D-Gateway/organs/knowledge_injector.py` | 70% | 静态知识完整；NKS 动态查询依赖 HoloMemory 可用性 |
| **HoloMemoryInjector** | `organs/D-Gateway/organs/holo_memory_injector.py` | 65% | token-overlap 评分完整；向量检索路径部分完成 |
| **NectarEngine** | `organs/D-Economy/organs/nectar_engine.py` | 75% | 5因子公式完整；守恒约束执行 |
| **EnergyLedger** | `organs/D-Economy/organs/energy_ledger.py` | 70% | SQLite 持久化完整；实时计费未接真实 LLM token 计量 |
| **EUMonitor** | `organs/D-Economy/` | 60% | 阈值告警完整；自动节流策略待实现 |
| **QualityJudge** | `organs/D-Economy/` | 55% | L1/L2 层完整；L3 LLM 评分层未接入 |
| **HoloMemory / NKS** | `organs/D-Memory/` | 65% | 文件索引完整；LanceDB 向量检索路径需依赖安装 |
| **D-Immunity / Sandbox** | `organs/D-Immunity/` | 70% | 沙箱守卫、规则矩阵完整；异常检测部分完成 |
| **D-Genesis** | `organs/D-Genesis/` | 50% | 原型萃取完整；CrystallizationGate 自动进化待完善 |
| **D-Excretion** | `organs/D-Excretion/` | 60% | 日志归档完整；主动 GC 策略待实现 |
| **Synapse Link (P2P)** | `nucleus/Z-Microkernel/` | 10% | **存根（Stub）**，未实现跨节点通信 |
| **认证/授权层** | 无 | 0% | **完全缺失**，当前无 Auth 层 |
| **流式结果协议** | 无 | 0% | **完全缺失**，结果为批量模式 |

### 2.2 关键依赖关系图

```mermaid
graph TD
    CLI[bos_cli] --> PM[PossessionManager]
    CLI --> SLM[SwarmLifecycleManager]
    CLI --> RA[ResultAggregator]
    CLI --> MCP_C[MCPClient]

    PM --> IC[IntentClassifier]
    PM --> KI[KnowledgeInjector]
    PM --> HMI[HoloMemoryInjector]
    PM --> H[Hatcher]

    KI --> NKS[NKS Knowledge Graph]
    HMI --> HM[HoloMemory]
    NKS --> HM

    H --> SLM
    H --> WC[WorkerContext]
    H --> MCP_S[MCPServerManager :7433]

    MCP_S --> RB[ResultBus]
    RB --> RA
    RA --> NE[NectarEngine]
    NE --> EL[EnergyLedger SQLite]
    NE --> EUM[EUMonitor]

    WC --> BM[BaseMembrane RWLock]
    BM --> ER[EnvResolver]

    style MCP_S fill:#f9f,stroke:#333
    style EL fill:#bbf,stroke:#333
    style HM fill:#bfb,stroke:#333
```

### 2.3 已知技术债务

1. **SwarmLifecycleManager 内存态**：蜂群状态仅存于进程内存，daemon 重启后全部丢失。高优先级债务。
2. **IntentClassifier 无 LLM 集成**：当前纯启发式分类，对模糊指令的精确率约 72%，存在误判风险。
3. **MCP 单节点**：`MCPServerManager` 无集群模式，多节点部署时无状态同步机制。
4. **EnergyLedger 与真实 Token 计量脱节**：EU 预算基于固定系数，未接入 LLM provider 的实际 token 消耗 API。
5. **QualityJudge L3 层缺失**：LLM 评分层接口已定义，但未接入任何 LLM provider，质量评估停留于结构检查。
6. **无认证层**：任何进程均可访问 MCP port 7433，生产环境存在安全风险。
7. **HoloMemory 向量检索依赖**：LanceDB + sentence-transformers 未在所有环境安装；知识注入降级为 token-overlap 评分。
8. **D-Excretion GC 策略缺失**：历史数据归档后无主动清理，长期运行后 `data/` 目录将持续膨胀。
9. **测试覆盖不均**：`tests/property/`（hypothesis 未安装）和部分 `tests/tools/` 存在 `ModuleNotFoundError`，影响 CI 完整性。
10. **角色-Worker 解耦未完成**：`docs/20-architecture/33-role-worker-decoupling.md` 已规划但未全部落地，角色记忆目前仍部分绑定于 Worker 实例。

---

## 3. 核心技术决策记录 (Architecture Decision Records)

> 以下 ADR 均基于代码中的实际实现，反映已做出的架构决定。

### ADR-001：使用 HTTP/JSON-RPC 2.0 作为 MCP 跨进程协议

**背景**：多种 Worker 类型（CLI 子进程、内部线程、外部 agent）需要统一的通信信道向 Orchestrator 回报结果。可选方案包括：Unix Domain Sockets、gRPC、共享内存文件、消息队列。

**决策**：选用 HTTP/JSON-RPC 2.0（端口 7433），以 `ThreadingMixIn + BaseHTTPRequestHandler` 实现。

**实现位置**：`organs/D-Gateway/organs/mcp_server.py`

**后果**：
- ✅ 零依赖，任何支持 HTTP 的 Worker（包括 Claude Code CLI）均可直接集成
- ✅ 调试友好，可用 `curl` 直接测试
- ✅ 协议规范（JSON-RPC 2.0 错误码 -32700 ~ -32603）
- ⚠️ 性能低于 Unix socket（额外 TCP 开销约 0.3ms/call）
- ⚠️ 单节点 HTTP 服务器，无法水平扩展
- ⚠️ 无认证层，端口暴露于 localhost 所有进程

---

### ADR-002：启发式意图分类（vs LLM-based）

**背景**：决定 Task 的复杂度分级以驱动蜂群大小是关键决策路径。LLM-based 分类精度更高，但引入延迟（500ms+）和 EU 成本。

**决策**：使用 77 个关键词 + 规则引擎的启发式分类，在接口层保留 `_enhance_with_llm()` 钩子但默认关闭。

**实现位置**：`organs/D-Execution/organs/intent_classifier.py`

**后果**：
- ✅ 分类延迟 < 5ms，零 EU 消耗
- ✅ 确定性输出，易于测试
- ⚠️ 对复杂中文/混合语意指令精度约 72%
- ⚠️ 词汇驱动，无法理解语义层面的复杂度（如"帮我改个字"实则涉及大重构）
- 🔮 LLM 增强路径已预留，可按需激活

---

### ADR-003：Thread-Safe Singleton ResultBus

**背景**：多个并发 Worker 进程通过 MCP 同时 post_result，需要线程安全的结果收集器。

**决策**：使用 `threading.Lock` 保护的单例 `ResultBus`，存储 `TaskResult` 列表供 `ResultAggregator` 批量消费。

**实现位置**：`organs/D-Execution/` (ResultBus 类)

**后果**：
- ✅ 线程安全，无竞争条件
- ✅ 简单可靠，无额外进程通信开销
- ⚠️ 内存态——进程重启后丢失所有未聚合结果
- ⚠️ 无流式消费，聚合只能在所有 Worker 完成后进行
- ⚠️ 单节点——跨机器 Worker 的结果无法汇聚

---

### ADR-004：File-backed WorkerContext (.bos_worker_*.json)

**背景**：Hatcher spawn 外部 CLI Worker 时，需要将任务上下文传递给子进程。可选方案：环境变量（长度限制）、stdin pipe、共享文件、命令行参数。

**决策**：将完整 `WorkerContext` 序列化为 JSON 文件（`.bos_worker_context.json`），路径通过环境变量 `BOS_CONTEXT_FILE` 传递。

**实现位置**：`nucleus/interfaces/worker_context.py`

**后果**：
- ✅ 无长度限制，可携带任意大小的 memory_slices 和 knowledge_context
- ✅ Worker 可随时重新读取上下文（幂等）
- ✅ 便于调试——可直接 `cat` 查看 Worker 接收到的完整上下文
- ⚠️ 文件 I/O 安全依赖操作系统文件权限，非沙箱环境存在读取风险
- ⚠️ 临时文件清理依赖 D-Excretion GC，如 GC 失效则积累 `.bos_worker_*.json` 文件

---

### ADR-005：BaseMembrane RWLock 沙箱隔离

**背景**：七大 Organ 在多线程环境中操作共享状态（内存、账本、配置），需要防止并发写入导致数据损坏。

**决策**：所有 Organ 操作通过 `BaseMembrane` 的 `acquire_read/write()` 方法获取锁，并维护审计缓存（hash-based）避免重复操作。

**实现位置**：`nucleus/Z-Spore/init/base_membrane.py`

**后果**：
- ✅ 读写锁粒度比全局锁更细，读操作可并发
- ✅ 审计缓存防止幂等操作的重复执行开销
- ✅ L0 Axiom 修改被 Pre-audit 拦截，需 @Prime 授权覆盖
- ⚠️ 无进程级隔离（沙箱是线程级），恶意 Worker 子进程可绕过
- ⚠️ RWLock 在高并发写压力下可能产生写饥饿

---

### ADR-006：BOS-URI 路由作为统一 Dispatch 机制

**背景**：Z-Microkernel 需要解耦 Caller 与 Organ 实现，支持未来跨节点路由扩展。

**决策**：设计 `bos://` URI scheme（如 `bos://organs/D-Execution/hatch`），通过 `URIRouter` 映射至 Organ handler 函数。

**实现位置**：`nucleus/Z-Microkernel/organs/`

**后果**：
- ✅ Caller 无需 import Organ 模块，通过 URI 松散耦合
- ✅ 路由表统一管理，可审计所有跨域调用
- ✅ URI scheme 天然支持未来扩展至 `bos://remote-node/...`
- ⚠️ 当前路由表是静态注册，动态注册能力有限
- ⚠️ 跨节点路由（远端 URI）仍为 Stub，未实现

---

### ADR-007：Energy Unit (EU) 作为统一资源计量货币

**背景**：需要统一量化 CPU 时间、LLM token、外部 API 调用等异质资源，以实现预算控制和 Nectar 奖励机制。

**决策**：定义抽象货币 EU（Energy Unit），所有资源消耗折算为 EU，由 `EnergyLedger` 持久化于 SQLite。

**实现位置**：`organs/D-Economy/organs/energy_ledger.py`

**后果**：
- ✅ 统一抽象使 Budget 控制独立于底层资源类型
- ✅ SQLite 提供轻量持久化，零外部依赖
- ⚠️ EU-to-token 折算系数目前为固定值，未接入实时定价
- ⚠️ 不同 LLM provider 的 token 成本差异未反映于 EU 汇率

---

### ADR-008：5 因子 Nectar 奖励公式

**背景**：需要激励 Worker 产出高质量、高效率的结果。奖励函数需要平衡质量、复杂度、时效性和资源效率。

**决策**：`Nectar = min(Base × Q × C × T × U, budget × 0.5)`，守恒约束：`session_nectar ≤ session_eu × 0.70`。

**实现位置**：`organs/D-Economy/organs/nectar_engine.py`

**后果**：
- ✅ 多因子平衡，避免单一维度的奖励劣化
- ✅ 守恒约束防止系统通货膨胀（Nectar 不能超过 EU 消耗的 70%）
- ✅ 质量低于 0.3 的结果获零奖励，过度消耗（> budget×2）同样零奖励
- ⚠️ 因子权重目前固定，无法根据任务类型自适应调整
- ⚠️ Q（质量分）目前仅来自 L1/L2 层评估，L3 LLM 评分未接入

---

### ADR-009：Package Discovery 仅限 lib/ 目录 (RFC-014)

**背景**：`organs/`、`nucleus/` 等目录有自己的路径约定，如果被自动 package discovery 扫描会产生 import 冲突。

**决策**：`pyproject.toml` 中 `find_packages()` 仅扫描 `lib/*`，其他模块通过 `sys.path` 动态添加。

**实现位置**：`pyproject.toml`，参考 `docs/90-internal/governance/adr/` 中 RFC-014

**后果**：
- ✅ 避免 namespace 冲突，目录结构保持灵活
- ⚠️ `sys.path` 手动管理增加了新贡献者的认知负担
- ⚠️ IDE 静态分析（MyPy、Pylance）可能无法正确解析非 lib/ 模块的类型

---

### ADR-010：SOUL.md 宪法文件作为系统最高权威

**背景**：系统需要一个不可修改的最高层级约束来源，防止自修改循环和越权操作。

**决策**：`SOUL.md` 定义 L0 宪法公理（Constitutional Axioms），所有 Agent 在 bootstrap 时读取并内化。代码层面通过 `BaseMembrane` Pre-audit 阻止任何修改 L0 内容的操作（除非 @Prime 显式授权）。

**实现位置**：`SOUL.md`（仓库根目录），`nucleus/Z-Spore/init/base_membrane.py`

**后果**：
- ✅ 宪法层不可被普通 Worker 修改，系统行为有最终边界保障
- ✅ SOUL.md 路径通过 `WorkerContext.soul_md_path` 注入，所有 Worker 可访问但不可改
- ⚠️ 宪法权威目前依赖约定（文件路径），无密码学签名验证
- ⚠️ @Prime 覆盖权限目前无多签机制，单点权威存在风险

---

### ADR-011：MessageEnvelope 作为跨系统标准消息格式

**背景**：内部线程 Worker、CLI 子进程 Worker、未来 HTTP Worker 之间需要统一的消息信封格式。

**决策**：定义 `MessageEnvelope`（`id, source, target, type, payload, context_hash, eu_budget, ttl`），所有消息通过 `ISynapseWorker` 接口流转。

**实现位置**：`docs/20-architecture/29-universal-synapse-architecture.md` + `nucleus/Z-Microkernel/`

**后果**：
- ✅ 统一抽象支持异质 Worker 互操作
- ✅ `context_hash` 支持消息幂等性检测
- ✅ `ttl` 支持消息过期自动清理
- ⚠️ MessageEnvelope 在 MCP 协议层的映射尚未完整规范化

---

## 4. 技术演进蓝图

### 4.1 近期（Next 3 months）— 稳定化与完善

**目标状态**：系统可在生产环境单节点可靠运行，核心功能无重大已知缺陷，测试覆盖率 ≥ 85%。

#### 技术任务

| 任务 | 模块 | 优先级 |
|------|------|--------|
| SwarmLifecycleManager 持久化（SQLite/Redis） | `organs/D-Execution/` | P0 |
| MCP Server 加入 Bearer Token 认证 | `organs/D-Gateway/organs/mcp_server.py` | P0 |
| QualityJudge L3 层接入 LLM API | `organs/D-Economy/organs/quality_judge.py` | P1 |
| IntentClassifier LLM 增强模式激活 | `organs/D-Execution/organs/intent_classifier.py` | P1 |
| EnergyLedger 接入 LLM Token 实时计量 | `organs/D-Economy/organs/energy_ledger.py` | P1 |
| D-Excretion 主动 GC 策略（TTL-based） | `organs/D-Excretion/` | P2 |
| 修复 tests/property + tests/tools 中的 ModuleNotFoundError | `tests/` | P2 |
| HoloMemory LanceDB 向量检索稳定化 | `organs/D-Memory/` | P2 |
| 角色-Worker 解耦全量落地 | `nucleus/interfaces/`, `organs/D-Execution/` | P1 |

**风险**：SwarmLifecycleManager 持久化需要考虑并发写入时的一致性；LLM 集成引入外部依赖，需降级策略（fallback to heuristics）。

**成功指标**：
- daemon 重启后蜂群状态恢复率 100%
- CI 中零 ModuleNotFoundError
- MCP 未授权访问测试通过率 100%

### 4.2 中期（3-9 months）— 核心能力扩展

**目标状态**：系统支持流式结果协议、多模型 Worker、完整的经济系统，以及完善的角色持久化生命周期。

#### 技术任务

**流式结果协议（Streaming Result Protocol）**：
- 设计 `StreamingResultBus`，支持 Server-Sent Events (SSE) 或 WebSocket
- `MCPServerManager` 新增 `/mcp/stream` endpoint
- `ResultAggregator` 支持增量聚合模式
- CLI `bos results --stream` 实时输出

**完整经济系统**：
- `EnergyLedger` 接入多 LLM Provider 实时定价（OpenAI、Anthropic、本地 Ollama）
- `NectarEngine` 因子权重自适应（基于历史任务数据学习）
- `QualityJudge` 三层完整激活：L1（语法）→ L2（测试结果）→ L3（LLM 语义评分）
- 实现 EU 跨会话累积与余额转移

**D-Memory 强化**：
- HoloMemory 全量切换至 LanceDB 向量检索（替代 token-overlap）
- FactGraph 语义关系图谱持久化
- NKS（Nucleus Knowledge Store）跨角色知识共享机制
- `KnowledgeInjector` 支持动态上下文窗口管理（避免超出 LLM context limit）

**CrystallizationGate 自动进化**：
- `organs/D-Genesis/` 实现 Archetype 基于使用频率的自动演化
- 低效 Worker 模板自动标记为 deprecated

**风险**：流式协议变更需同步更新 CLI、MCPClient、Worker SDK，改动面较大；LanceDB 依赖安装在不同 OS 存在兼容性问题。

**成功指标**：
- 首个 TaskResult 到 CLI 显示延迟 < 1s（流式模式）
- QualityJudge L3 层 Kappa 系数 > 0.7（与人工评分对比）
- HoloMemory 向量检索召回率 > 80%（测试集）

### 4.3 远期（9-18 months）— 分布式联邦化

**目标状态**：B-OS 支持多节点 P2P 联邦，蜂群可跨机器分布式调度，实现真正的"数字生命体网络"。

#### 技术任务

**Synapse Link 实现（当前 Stub → 真实 P2P）**：
- 替换 `nucleus/Z-Microkernel/` 中的 Synapse Link stub
- 设计 Gossip Protocol 节点发现（`organs/D-Gateway/` 扩展）
- `BOS_CLUSTER_KEY` 用于节点间认证（已预置环境变量）
- 实现 `bos://remote-node/...` URI 路由至远端节点

**MCP 集群模式**：
- `MCPServerManager` 支持 Leader/Follower 选举（Raft 简化版或 etcd 集成）
- 跨节点 ResultBus 汇聚（分布式消息队列）
- 多节点 EnergyLedger 同步（最终一致性）

**分布式蜂群调度**：
- `SwarmLifecycleManager` 感知集群节点负载
- Worker 可调度到远端节点执行（`Hatcher` 新增 remote_subprocess handler）
- `TaskResult` 跨节点路由回发起节点

**密码学身份与零信任架构**：
- SOUL.md 宪法文件的 Ed25519 签名验证
- @Prime 授权的多签机制（M-of-N）
- Worker 身份证书（X.509 或 DID）

**风险**：P2P 联邦是系统最复杂的演进，网络分区、拜占庭容错、时钟同步均需专项设计。建议先实现主从拓扑（1 主 + N 从），再迭代至全 P2P mesh。

**成功指标**：
- 3 节点集群中单节点故障后蜂群任务自动迁移 < 30s
- 跨节点 Worker 通信延迟 P99 < 50ms（局域网）
- SOUL.md 签名验证通过率 100%

---

## 5. 技术风险评估

| 风险 | 影响 | 概率 | 缓解策略 |
|------|------|------|----------|
| SwarmLifecycleManager 内存态丢失 | 高：任务状态不可恢复 | 高：每次 daemon 重启必现 | **近期 P0**：SQLite 持久化 |
| MCP 端口 7433 无认证 | 高：本地其他进程可伪造 TaskResult | 中：需要恶意本地进程 | 近期 P0：Bearer Token |
| LanceDB 安装兼容性 | 中：知识注入降级为 token-overlap | 中：ARM/M系列 Mac 已知问题 | 保持 fallback 路径完整 |
| IntentClassifier 误判 | 中：蜂群大小不合理（过大/过小）浪费 EU | 中：对语义复杂 prompt 约 28% 误判 | 中期：LLM 增强模式 |
| QualityJudge L3 缺失 | 中：Nectar 奖励基于不完整质量信号 | 确定：当前 L3 未实现 | 中期 P1：接入 LLM 评分 |
| EU 与真实 Token 成本脱节 | 低-中：预算控制失准 | 高：当前固定折算 | 中期：接入 Provider 定价 API |
| 角色记忆绑定 Worker 实例 | 高：角色"记忆"在 Worker 重启后丢失 | 中：解耦未完成场景 | 近期 P1：角色-Worker 解耦落地 |
| D-Excretion GC 缺失 | 低：磁盘空间缓慢耗尽 | 低：短期无感知 | 近期 P2：TTL-based 自动清理 |
| Python GIL 限制 CPU 并发 | 中：内部线程 Worker 无真正并行 | 确定：GIL 存在 | 评估 ProcessPoolExecutor 迁移 |
| Synapse Link Stub | 高：无跨节点能力 | 确定：当前为 stub | 远期核心项目 |

---

## 6. 性能与可扩展性设计

### 6.1 当前性能基准

基于代码中 `tests/benchmark/` 和 `tests/performance/` 的框架，当前可测量基准：

| 指标 | 预估值 | 测量条件 |
|------|--------|----------|
| IntentClassifier 分类延迟 | < 5ms | 单进程，启发式模式 |
| MCP post_result RTT | < 10ms | localhost HTTP |
| Hatcher CLI spawn 延迟 | 100-500ms | 含 Python 解释器启动 |
| Hatcher internal_thread spawn | < 10ms | 无额外进程开销 |
| ResultAggregator 合成（N=5 workers） | < 50ms | 批量模式 |
| EnergyLedger 写入 | < 5ms | SQLite WAL 模式 |
| HoloMemory token-overlap 检索 | < 100ms | 1000条记录 |
| HoloMemory LanceDB 向量检索 | < 20ms | 向量索引已构建 |

### 6.2 瓶颈分析

**当前瓶颈（按优先级）**：

1. **CLI Worker 冷启动**（100-500ms）：每个 `agent_cli` Handler 启动新 Python 解释器进程，进程池或 Persistent Worker 可将延迟降至 < 50ms。
2. **批量结果聚合**（阻塞）：`ResultAggregator.aggregate()` 需等待所有 Worker 完成，无增量输出。流式协议可解决。
3. **MCP Server 单线程序列化**：`ThreadingMixIn` 虽支持并发连接，但 `ResultBus` 写入仍串行。高并发 Worker（> 20）时可能出现锁争用。
4. **HoloMemory fallback 模式**：token-overlap 评分时间复杂度 O(N×M)，记录超过 10,000 条后性能下降显著。

### 6.3 扩展性设计原则

**水平扩展限制**：当前架构基本是单节点垂直扩展。以下设计已为水平扩展预留接口：

- `BOS_CLUSTER_KEY` 环境变量预置
- `bos://` URI scheme 支持 remote 路由（待实现）
- `EnergyLedger` 采用 SQLite（可替换为 PostgreSQL 或分布式 KV）
- `MCPServerManager` 端口可配置（`BOS_MCP_PORT`）

**扩展路径**：
```
阶段1 (当前): 单节点，单 daemon，N 个本地 Worker
阶段2 (中期): 单节点，多 MCP Server 实例（不同端口），负载均衡
阶段3 (远期): 多节点集群，P2P Synapse Link，分布式 ResultBus
```

---

## 7. 安全架构

### 7.1 威胁模型

SharedBrain B-OS 的威胁面来自三个层次：

| 威胁 | 来源 | 当前防线 | 缺口 |
|------|------|----------|------|
| 恶意 Worker 注入虚假 TaskResult | 本地进程访问 MCP:7433 | 无 | **完全暴露** |
| Worker 越权访问 L0 Axioms | `_sandbox_active` 绕过 | BaseMembrane Pre-audit | 无进程级隔离 |
| EU 预算耗尽攻击 | 提交高复杂度任务 | `budget×2` 硬止损 | IntentClassifier 可被绕过 |
| SOUL.md 篡改 | @Prime 身份伪造 | 文件系统权限 + Pre-audit | 无密码学验证 |
| Worker 数据泄露 | `.bos_worker_*.json` 未加密 | OS 文件权限 | 明文存储敏感上下文 |
| 无限蜂群生成 DoS | 递归任务提交 | `MAX_INSTANCES=3/5` | 跨会话无全局 Worker 上限 |

### 7.2 BaseMembrane 防线设计

`nucleus/Z-Spore/init/base_membrane.py` 实现了三层防线：

```
L1 - Pre-audit（事前审计）
│ 检查操作是否违反 L0 Axiom
│ 阻止未经授权的 L0 内容修改
│
L2 - RWLock 隔离（并发防护）
│ acquire_read() / acquire_write()
│ 审计缓存（hash-based）避免重复操作
│
L3 - Post-reflection（事后记录）
  所有状态变更写入审计日志
  为 D-Immunity 异常检测提供输入
```

**局限性**：BaseMembrane 是线程级沙箱，对 `Hatcher` spawn 的子进程无约束力。子进程可绕过所有 BaseMembrane 防线，这是当前最大安全缺口。

### 7.3 Worker 隔离策略

**当前实现的隔离级别**：

| Worker 类型 | 隔离级别 | 机制 |
|-------------|----------|------|
| `internal_thread` | 低：共享进程内存 | threading.Lock |
| `cli_subprocess` | 中：独立进程，独立内存 | subprocess.Popen + env whitelist |
| `agent_cli` (Claude Code) | 中：独立进程 | subprocess.Popen + BOS_CONTEXT_FILE |

**建议强化路径**：
1. 近期：为 `cli_subprocess` 和 `agent_cli` 启用 macOS Sandbox profiles 或 Linux seccomp
2. 中期：使用 Docker/OCI 容器作为 Worker 运行时（`docker_subprocess` handler）
3. 远期：TEE（Trusted Execution Environment）用于高安全 Worker

---

## 8. 测试架构

### 8.1 当前测试覆盖

| 测试类型 | 目录 | 状态 | 备注 |
|----------|------|------|------|
| Unit Tests | `tests/unit/` | ✅ 稳定 | 覆盖各 Organ 核心逻辑 |
| Integration Tests | `tests/integration/` | ✅ 稳定 | 多组件协作流程 |
| E2E Tests | `tests/e2e/` | ⚠️ 需 daemon | `requires_daemon` marker |
| Architecture Tests | `tests/architecture/` | ✅ 稳定 | 架构不变量检查 |
| Chaos Tests | `tests/chaos/` | ⚠️ 实验性 | 数字遗忘和恢复场景 |
| Contract Tests | `tests/contracts/` | ✅ 稳定 | 接口契约验证 |
| Benchmark Tests | `tests/benchmark/` | ⚠️ 手动触发 | `benchmark` marker |
| Performance Tests | `tests/performance/` | ⚠️ 手动触发 | 负载压测 |
| Property Tests | `tests/property/` | ❌ 依赖缺失 | hypothesis 未安装 |
| Fuzz Tests | `tests/fuzz/` | ⚠️ 实验性 | 模糊测试框架 |
| Nucleus Tests | `nucleus/` 内嵌 | ✅ 稳定 | 协议单元测试 |
| Organ Tests | `tests/organs/` | ✅ 稳定 | Organ 组件测试 |

**覆盖率目标**：85%（`pyproject.toml: fail_under = 85`，`branch = true`）

### 8.2 测试分层策略

```
┌─────────────────────────────────────┐
│          E2E Tests (少量)            │  ← 真实 daemon + 真实 Worker
│    tests/e2e/, requires_daemon      │
├─────────────────────────────────────┤
│        Integration Tests            │  ← 多组件协作，Mock 外部依赖
│        tests/integration/           │
├─────────────────────────────────────┤
│          Unit Tests (大量)           │  ← 单组件，全 Mock
│     tests/unit/, tests/organs/      │
└─────────────────────────────────────┘
```

**Pytest Markers 驱动 CI 分层**：
- 快速 CI（< 2min）：默认，排除 `slow`, `benchmark`, `e2e`, `ollama`, `requires_daemon`
- 集成 CI（< 10min）：加入 `integration`
- 完整 CI（< 30min）：加入 `e2e`（需 daemon）
- 本地 Benchmark：`pytest -m benchmark`

### 8.3 缺失的测试类型

1. **混沌工程测试（Chaos Engineering）**：`tests/chaos/` 存在但覆盖有限，缺少 MCP Server 崩溃恢复、Worker 进程被 kill 等场景
2. **属性测试（Property-based Testing）**：`tests/property/` 中 hypothesis 未安装，NectarEngine 公式和 IntentClassifier 等适合属性测试的组件无覆盖
3. **安全测试**：无针对 MCP 未认证访问、BaseMembrane 绕过的专项安全测试
4. **性能回归测试**：benchmark 测试存在但无 CI 自动对比基准的机制
5. **Mutation Testing**：未配置 mutmut 或类似工具检测测试有效性
6. **跨平台测试**：LanceDB 在 ARM/x86 的兼容性测试缺失

---

## 9. 技术依赖清单

### 9.1 核心依赖

| 包 | 版本约束 | 用途 | 许可证 | 可替代方案 |
|----|----------|------|--------|------------|
| `fastapi` | >=0.130.0 | bos_daemon HTTP API | MIT | Flask, aiohttp |
| `uvicorn` | >=0.22.0 | ASGI 服务器 | BSD | hypercorn, gunicorn |
| `mcp[cli]` | >=1.3.0 | Claude MCP SDK | MIT | 自研 JSON-RPC |
| `pyyaml` | >=6.0.1 | 配置文件解析 | MIT | tomllib（标准库） |
| `jsonschema` | >=4.17.3 | Schema 验证 | MIT | pydantic |
| `jinja2` | >=3.1.2 | 模板渲染 | BSD | mako, chevron |
| `psutil` | >=7.0.0 | 进程/资源监控 | BSD | resource（标准库，有限） |
| `requests` | >=2.32.0 | MCPClient HTTP 请求 | Apache 2.0 | httpx（推荐迁移） |
| `websockets` | >=11.0.3 | 实时通信（未来） | BSD | aiohttp ws |
| `cryptography` | >=41.0.0 | 密钥管理 | Apache/BSD | pyca/nacl |
| `python-dotenv` | >=1.0.0 | 环境变量加载 | BSD | decouple |
| `watchdog` | >=3.0.0 | 文件变更监控 | Apache 2.0 | inotify（Linux only） |

### 9.2 可选依赖（增强功能）

| 包 | 版本约束 | 用途 | 缺失时的降级行为 |
|----|----------|------|------------------|
| `lancedb` | >=0.5.0 | HoloMemory 向量检索 | 降级至 token-overlap 评分 |
| `sentence-transformers` | >=2.3.0 | 文本嵌入 | 向量检索不可用 |
| `numpy` | >=1.26.0,<3.0.0 | 数值计算 | 部分向量运算失效 |
| `transformers` | >=4.30.0,<5.0.0 | 本地 LLM 推理 | 依赖外部 API |
| `tree-sitter` | >=0.21.0 | 代码语法解析 | 代码分析功能不可用 |
| `hypothesis` | 未固定 | 属性测试 | `tests/property/` 全部跳过 |

### 9.3 许可证兼容性

所有核心依赖均为 MIT / Apache 2.0 / BSD，与项目（当前无明确许可证声明）兼容，不存在 GPL 传染性风险。

**建议**：在 `pyproject.toml` 中声明 `license = "MIT"` 或 `"Proprietary"`，避免分发时产生歧义。

---

## 10. 与竞品的技术对比

| 维度 | SharedBrain B-OS | LangChain | CrewAI | AutoGPT | Temporal.io |
|------|-----------------|-----------|--------|---------|-------------|
| **核心定位** | 数字生命体 OS | LLM 调用编排框架 | 多角色 Agent 团队 | 自主 Goal-seeking Agent | 工作流编排引擎 |
| **架构模式** | 微内核 + 七大器官 | 链式 Pipeline | 角色-任务图 | 规划-执行循环 | 有状态工作流 DAG |
| **Worker 隔离** | 进程级 + 线程级 | 无（同进程） | 无（同进程） | 无 | Workflow Worker 进程 |
| **资源计量** | EU + Nectar 经济系统 | 无 | 无 | 无 | 无（需自定义） |
| **状态持久化** | 部分（SQLite，内存有缺口）| 无（需 LangGraph） | 无 | 文件系统 | 完整（事件溯源）|
| **跨进程通信** | HTTP JSON-RPC 2.0 :7433 | 无 | 无 | 无 | gRPC + event sourcing |
| **安全模型** | BaseMembrane（线程级）| 无 | 无 | 无 | 工作流级隔离 |
| **分布式支持** | Stub（待实现）| 无 | 无 | 无 | **原生分布式** |
| **流式结果** | ❌ 未实现 | 部分（streaming callbacks）| ❌ 无 | ❌ 无 | ✅ 内置 |
| **生态成熟度** | 实验性（v5.4.1 Beta）| 成熟（生产就绪）| 成熟 | 成熟 | **企业级成熟**|
| **宪法/价值观层** | ✅ SOUL.md + L0 Axioms | ❌ 无 | ❌ 无 | ❌ 无 | ❌ 无 |
| **角色持久化身份** | ✅ 设计中（解耦进行中）| ❌ 无 | ⚠️ 部分 | ❌ 无 | ❌ 无 |
| **自适应经济激励** | ✅ Nectar 5-factor | ❌ 无 | ❌ 无 | ❌ 无 | ❌ 无 |

**竞争差异化优势**：
1. **宪法层（SOUL.md + L0 Axioms）**：业界唯一具备不可变价值观约束层的 Agent OS，其他框架均无
2. **EU/Nectar 经济系统**：将资源消耗类比生物代谢，激励机制内置于 OS 层，而非应用层
3. **角色持久化身份**：跨 Worker 实例的角色记忆连续性是独特设计，CrewAI 角色在任务结束后不保留记忆
4. **微内核架构**：七大 Organ 边界清晰，各自可独立演进，比 LangChain 的单体 pipeline 更易维护

**竞争劣势（需正视）**：
1. **分布式能力**：Temporal.io 的分布式状态机远优于当前 Stub 状态的 Synapse Link
2. **生态成熟度**：LangChain 拥有数千 Integration，B-OS 目前仅 Claude Code + 内部线程
3. **文档与 DX**：成熟框架有完整的 Getting Started 教程，B-OS 的学习曲线显著更陡

---

## 附录 A：目录结构完整索引

```
SharedBrain/
├── nucleus/
│   ├── Z-Core/
│   │   ├── L0-Genome/          # 不可变宪法公理
│   │   ├── L1-Intent/          # 意图层规则
│   │   └── L2-Law/             # 执法层规则
│   ├── Z-Microkernel/
│   │   ├── organs/             # URIRouter, CognitiveBus, TaskOrchestrator
│   │   └── meta_protocol/      # Synapse Link (stub)
│   └── Z-Spore/
│       ├── init/               # BaseMembrane, EnvResolver
│       ├── archetypes/workers/ # swarm_spores.yaml
│       └── dna/                # Meta-protocol config
├── organs/
│   ├── D-Execution/organs/     # Hatcher, SwarmLifecycleManager, IntentClassifier, ResultAggregator
│   ├── D-Economy/organs/       # NectarEngine, EnergyLedger, EUMonitor, QualityJudge
│   ├── D-Memory/               # HoloMemory, FactGraph, NKS
│   ├── D-Immunity/             # Sandbox guards, AnomalyDetector, RuleMatrix
│   ├── D-Genesis/              # CrystallizationGate
│   ├── D-Excretion/            # LogArchive, GC
│   └── D-Gateway/organs/       # MCPServerManager, MCPClient, KnowledgeInjector, HoloMemoryInjector
├── bin/
│   ├── bos_cli/                # CLI commands: possess, task, swarm, results, mcp
│   └── bos_daemon/             # Long-running daemon (port 7420)
├── tests/
│   ├── unit/, integration/, e2e/, architecture/
│   ├── chaos/, contracts/, benchmark/, performance/
│   ├── property/, fuzz/
│   └── organs/, nucleus/, tools/
├── docs/
│   ├── 20-architecture/        # 本文档所在目录
│   ├── 50-reference/           # 简化架构指南
│   └── 90-internal/governance/ # ADRs, RFCs
├── roles/                      # 角色定义 YAML 文件
├── data/                       # 运行时数据 (bos_mcp/, holo_memory/, ...)
├── SOUL.md                     # 宪法文件（不可修改）
├── version.json                # v5.4.1 Beta
└── pyproject.toml              # 项目配置
```

---

## 附录 B：关键环境变量速查

| 变量 | 默认值 | 用途 |
|------|--------|------|
| `BOS_ROOT` | 自动检测 | 项目根路径（软编码基准） |
| `BOS_MCP_PORT` | 7433 | MCP Server 监听端口 |
| `BOS_DAEMON_URL` | http://127.0.0.1:7420 | Daemon REST API 端点 |
| `BOS_EU_LOW_THRESHOLD` | 100 | EU 低余额告警阈值 |
| `BOS_EU_CHECK_INTERVAL` | 30 | EUMonitor 检查间隔（秒）|
| `BOS_WORKER_ID` | 注入 | Worker 唯一标识符 |
| `BOS_ROLE_ID` | 注入 | Worker 所扮演角色 ID |
| `BOS_TASK_ID` | 注入 | Worker 所执行任务 ID |
| `BOS_SESSION_ID` | 生成 | 编排会话 ID |
| `BOS_MCP_ENDPOINT` | 注入 | Worker 连接的 MCP 端点 |
| `BOS_CONTEXT_FILE` | 注入 | WorkerContext JSON 文件路径 |
| `BOS_AGENT_ID` | 可选 | 用于信任级别推断 |
| `BOS_CLUSTER_KEY` | 未设置 | 联邦节点认证密钥（预留）|

---

*本文档由架构委员会（CTO: @Prime）于 2026-03-07 编写，基于 v5.4.1 代码库现状分析。  
所有"待实现"项均已在演进蓝图（Section 4）中规划时间线。*

*技术蓝图是活文档，应随每个重大架构决策同步更新。*
