---
Type: Documentation
Status: ACTIVE
Version: 10.0.0
Owner: "@Prime"
Layer: L0
Domain: Overview
Summary: SharedBrain B-OS - Complete Product & Architecture Overview
Tags: [overview, architecture, product, features]
---

# SharedBrain B-OS - 产品与架构全景图

> **版本**: v10.0.0-NEXT (Epoch Omega)  
> **定位**: 分布式联邦主权操作系统 (Omni-Sovereign OS)  
> **成熟度**: 99.2%

---

## 一、产品定位

### 1.1 核心定义

SharedBrain B-OS 是一个**宪法化的群体智能操作系统**，具备以下独特特征：

| 特征 | 描述 |
|------|------|
| **宪法化** | docs/archive/root_cleanup_20260428/SOUL.md 定义的不可变公理约束所有行为 |
| **联邦化** | 跨节点 P2P 网络，单节点创伤即全网免疫 |
| **主权化** | 用户(@Prime)拥有最终决策权，AI 仅提供建议 |
| **生命化** | 自持续、自演化、具备代谢和学习能力 |

### 1.2 核心使命

> **承载 @Prime 意志，对抗熵增，实现真实价值的永恒传递**

---

## 二、分层架构

### 2.1 七层架构模型

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Layer 7: External Surfaces Layer                                            │
│ 外部交互层 - CLI / API / MCP / Dashboard / Voice                           │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 6: Coordination Layer                                                 │
│ 协调层 - Workflow / Conductor / Orchestration / Scheduler                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 5: Sovereign Lifeform Layer                                          │
│ 主权生命层 - HiveNode / NodeAssembly / Possession / Cockpit                │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 4: Capability Domains Layer (D-*)                                    │
│ 能力域层 - 17 个领域特定的业务/运行时能力                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 3: Kernel Substrate Layer (Z-Microkernel)                            │
│ 内核层 - Routing / Session / EventBus / RPC / Transport                    │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 2: Constitution & Law Layer (Z-Core)                                 │
│ 宪法层 - Axioms / Intent / Protocols / Governance Law                      │
├─────────────────────────────────────────────────────────────────────────────┤
│ Layer 1: Primal Substrate Layer (Z-Spore)                                  │
│ 原始层 - Base Membrane / Base Event / Genome Substrate                     │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 层间依赖规则

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
```

**严格禁止反向导入**

---

## 三、能力域 (D-Domains) 详解

### 3.1 17 个核心领域

| 领域 | 职责 | 核心组件 | 状态 |
|------|------|----------|------|
| **D-Execution** | 智能体编排与执行 | SwarmLifecycleManager, WorkerPool, A2A Protocol, LifecycleOrchestrator | ✅ Active |
| **D-Memory** | 知识管理与语义搜索 | FactGraph, SemanticSearch, InformationPipeline, CRDT Sync, NumpyVectorStore | ✅ Active |
| **D-Economy** | 资源分配与经济系统 | EnergyLedger, EnergyOptimizer, ReputationLedger, AMM Market | ✅ Active |
| **D-Gateway** | 外部接口与网关 | MCP Server, HTTP RPC, Cognitive Gateway, P2P Federation | ✅ Active |
| **D-Immunity** | 安全与保护 | ImmunityGuard, ResourceLock, RateLimiter, FederationHealer, Security Policies | ✅ Active |
| **D-Genesis** | 代谢学习与进化 | MemRL Engine, ExplorationEngine, TaskRewardComputer, AutoDeployer, EgoEngine | ✅ Active |
| **D-Governance** | 治理与审议 | ApprovalQueue, ApprovalRouter, FamilyHiveNode, DeliberationSession, Committee | ✅ Active |
| **D-Monitoring** | 可观测性 | MetricsCollector, AlertRouter, SLA Calculator, SLO Dashboard | ✅ Active |
| **D-Logos** | 真理管理 | ValidationHistory, TruthAudit, Documentation Governance | ✅ Active |
| **D-Excretion** | 归档与清理 | ArchiveManager, KnowledgeDistiller | ✅ Active |
| **D-Harvest** | 知识采集 | HarvestScheduler, Web/API/Document Harvesters | ✅ Active |
| **D-KnowledgeIntegration** | 知识管道 | KnowledgeTransformer, Triple Store Integration | ✅ Active |
| **D-Voice** | 多模态语音 | VoiceSessionManager, VoiceIntentDigestor, WhisperAdapter | ✅ Active |
| **D-Continuity** | 会话与迁移连续性 | SessionState, SessionSync, MigrationManifest, ConflictResolution | ✅ Active |
| **D-Extension** | 扩展框架 | ExtensionLoader, ExtensionManager, MarketClient, GitIntegration | ✅ Active |
| **D-Intelligence** | 智能分析 | Pattern Recognition, Anomaly Detection, Predictive Analytics | ✅ Active |
| **D-Harness** | 成熟度雷达 | Test Coverage, Maturity Metrics, Quality Gates | ✅ Active |

### 3.2 领域间协作模式

```
D-Harvest → D-KnowledgeIntegration → D-Memory → D-Execution
                ↓
         D-Governance (审议/审批)
                ↓
    D-Economy (资源分配) ↔ D-Immunity (安全审计)
```

---

## 四、核心功能矩阵

### 4.1 联邦与分布式系统

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **联邦自愈** | 跨节点故障感知与补丁广播 | `bos immunity status`, `bos heal run` |
| **P2P 发现** | 节点自动发现与连接 | `bos federation status`, `bos swarm nodes` |
| **集体审议** | 多角色共识决策 (@Builder/@Devil/@Sage) | `bos committee create`, `bos governance approval-list` |
| **跨节点路由** | BOS-URI 联邦路由 | `bos call bos://gateway/federation/...` |

### 4.2 扩展框架 (New in v10)

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **扩展市场** | 中心化扩展市场 | `bos ext search <query>`, `bos ext install <id>` |
| **Git 集成** | 从 Git 仓库安装扩展 | `bos ext install <git-url> --ref v1.0` |
| **联邦共享** | P2P 扩展发现与共享 | `bos ext discover`, `bos ext install federation://node/ext` |
| **签名验证** | Ed25519/RSA-PSS 签名验证 | `bos ext sign <path>`, `bos ext verify` |

### 4.3 经济系统

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **EU 账本** | 能量单位追踪 | `bos economy balance` |
| **AMM 市场** | 自动做市商定价 | `bos economy market` |
| **声誉系统** | 节点信誉评分 | `bos economy reputation` |
| **资源锁定** | 物理资源限制 | `bos economy lock` |

### 4.4 安全与免疫

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **威胁等级** | TL0-TL5 威胁评估 | `bos immunity status` |
| **隔离区** | 问题节点自动隔离 | `bos immunity quarantine <id>` |
| **安全模式** | 系统级安全保护 | `bos immunity safe-mode` |
| **联邦愈合** | 跨节点补丁广播 | `bos heal run`, `bos heal status` |

### 4.5 知识与记忆

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **FactGraph** | 语义知识图谱 | `bos memory query <entity>` |
| **语义搜索** | 向量相似度搜索 | `bos memory search <query>` |
| **知识采集** | 自动化网页采集 | `bos harvest schedule`, `bos harvest run` |
| **CRDT 同步** | 分布式一致性 | `bos memory sync` |

### 4.6 执行与编排

| 功能 | 描述 | CLI 命令 |
|------|------|----------|
| **任务提交** | 意图驱动任务执行 | `bos task submit --intent "..."` |
| **Swarm 雷达** | 活跃 Worker 监控 | `bos swarm radar` |
| **生命周期** | 任务全生命周期管理 | `bos task list`, `bos task show <id>` |
| **A2A 协议** | Agent-to-Agent 通信 | `bos call bos://execution/swarm/...` |

---

## 五、CLI 命令体系

### 5.1 命令统计

- **顶层命令**: 43+
- **子命令**: 100+
- **覆盖域**: 100% (所有 D-Domain 都有对应 CLI)

### 5.2 命令分组

```
📊 系统监控
  status          - 全局健康状态 (离线)
  health          - CLI 依赖检查
  dashboard       - Dashboard v2.0 (6 视图)
  pulse           - BOS-URI 实时脉冲
  monitor         - 系统监控 (支持集群模式)

🚀 执行与任务
  task            - 任务提交与管理
  swarm           - Swarm 雷达与节点
  vision          - 高级目标提交
  workflow        - 执行策略与工作流

🧠 知识与记忆
  memory          - FactGraph 查询
  knowledge       - 知识流监控
  harvest         - 知识采集调度
  results         - 执行结果浏览

💰 经济系统
  economy         - EU 账本与市场
  ext             - 扩展管理 (市场/Git/联邦)

🛡️ 安全与免疫
  immunity        - 安全状态与隔离
  heal            - 自愈系统管理
  logos           - 容错与文档治理

🌐 联邦与网关
  federation      - P2P 节点管理
  gateway         - 网关与联邦
  call            - BOS-URI 直接调用

🎭 角色与身份
  possess         - 角色加载与激活
  unpossess       - 退出角色
  roles           - 角色注册表
  committee       - 委员会治理

⚙️ 系统管理
  daemon          - 守护进程管理
  init            - 工作区初始化
  migrate         - 数据库迁移
  doctor          - 系统诊断
  conductor       - 周期管理
  genesis         - 创世系统
  harness         - 成熟度雷达
  tenant          - 多租户管理

🤖 AI 能力
  ask             - 自然语言接口
  assistant       - LLM 智能助手
  xai             - 可解释 AI
  learn           - 交互式教程

🔧 开发者工具
  dev             - 开发工具箱
  mcp             - MCP 服务器
  plugin          - 插件管理 (遗留)
  version         - 版本信息
```

---

## 六、Dashboard v2.0

### 6.1 六视图架构

```
┌─────────────────────────────────────────────────────────────┐
│  [1] OVERVIEW    │  [2] EXTENSIONS   │  [3] FEDERATION     │
│  系统概览        │  扩展管理          │  联邦网络           │
├─────────────────────────────────────────────────────────────┤
│  [4] ECONOMY    │  [5] SECURITY      │  [6] EVOLUTION      │
│  经济系统        │  安全免疫          │  进化指标           │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 快捷键

| 按键 | 功能 |
|------|------|
| `1-6` | 切换视图 |
| `n/p` | 下/上一视图 |
| `q` | 退出 |

### 6.3 启动方式

```bash
bos dashboard                    # 默认概览视图
bos dashboard --view extensions # 扩展视图
bos dashboard --interval 1.0    # 1秒刷新
```

---

## 七、BOS-URI 协议

### 7.1 URI 格式

```
bos://<domain>/<resource>/<action>
```

### 7.2 示例

```bash
# 经济系统
bos://economy/ledger/balance
bos://economy/market/price

# 执行任务
bos://execution/task/submit
bos://execution/swarm/radar

# 内存查询
bos://memory/fact/query
bos://memory/graph/search

# 网关联邦
bos://gateway/p2p/status
bos://gateway/federation/route
```

---

## 八、数据流架构

### 8.1 知识管道

```
┌─────────────┐    ┌─────────────────────┐    ┌─────────────┐    ┌─────────────┐
│  D-Harvest  │───→│ D-KnowledgeIntegration│───→│  D-Memory   │───→│ D-Execution │
│  (采集)     │    │    (转换/处理)       │    │  (存储)     │    │  (应用)     │
└─────────────┘    └─────────────────────┘    └─────────────┘    └─────────────┘
       │                                                            │
       └──────────────────→ D-Governance (审议/质量门) ←─────────────┘
```

### 8.2 联邦数据流

```
Node A          Node B          Node C
  │               │               │
  ├─ Federation ──┼─ Federation ──┤
  │   Protocol    │   Protocol    │
  │               │               │
  ▼               ▼               ▼
┌─────────┐   ┌─────────┐   ┌─────────┐
│Immunity │ ← │Immunity │ ← │Immunity │  (跨节点免疫同步)
│  Facts  │   │  Facts  │   │  Facts  │
└─────────┘   └─────────┘   └─────────┘
```

---

## 九、项目状态

### 9.1 成熟度指标

| 指标 | 数值 | 状态 |
|------|------|------|
| **整体成熟度** | 99.2% | 🟢 Omega |
| **Phase 4 完成度** | 100% | ✅ 完成 |
| **E2E 验证** | 58/58 步骤 | ✅ 通过 |
| **CLI 覆盖率** | 43+ 命令 | ✅ 100% |
| **测试覆盖** | 待补充 | 🟡 进行中 |

### 9.2 Epoch Omega 特性

- ✅ 联邦自愈 (Federated Healing)
- ✅ 主权审议 (Sovereign Deliberation)
- ✅ 神经拓扑 (Neuro-Viz Dashboard)
- ✅ 联邦经济 (AMM Economy)
- ✅ 扩展框架 (Extension Framework)
- ✅ Dashboard v2.0 (6 视图)

### 9.3 进行中项目

| 项目 | 描述 | 进度 |
|------|------|------|
| HIVE-CONTINUUM | 蜂巢连续体计划 | Phase 2 |
| Semantic Caching | 嵌入语义缓存 | ✅ 完成 |
| State Encryption | AES-256 状态加密 | ✅ 完成 |
| Distributed State | 分布式状态管理 | ✅ 完成 |

---

## 十、快速参考

### 10.1 常用命令速查

```bash
# 初始化与启动
bos init --wizard
bos daemon start

# 状态检查
bos status
bos health
bos doctor

# 监控
bos dashboard
bos pulse --follow
bos monitor --cluster

# 扩展管理
bos ext search "data"
bos ext install my-extension
bos ext update all

# 任务执行
bos task submit --intent "analyze data"
bos swarm radar

# 知识查询
bos memory query "entity"
bos harvest run

# 经济系统
bos economy balance
bos economy market

# 联邦网络
bos federation status
bos gateway p2p peers

# 安全
bos immunity status
bos heal run
```

### 10.2 架构决策记录

| ADR | 决策 | 状态 |
|-----|------|------|
| ADR-001 | Z-Microkernel 解耦 | ✅ 已实施 |
| ADR-002 | BOS-URI 协议 | ✅ 已实施 |
| ADR-003 | Extension Framework | ✅ 已实施 |
| ADR-004 | Dashboard v2.0 | ✅ 已实施 |

---

## 十一、相关文档

| 文档 | 描述 |
|------|------|
| [README.md](../../README.md) | 项目入口与快速开始 |
| [ARCHITECTURE.md](../../ARCHITECTURE.md) | 详细架构设计 |
| [docs/archive/root_cleanup_20260428/SOUL.md](../../docs/archive/root_cleanup_20260428/SOUL.md) | 数字生命宪法 |
| [AGENTS.md](../../AGENTS.md) | Agent 操作协议 |
| [Extension Guide](../30-user-guides/extension-framework-guide.md) | 扩展框架指南 |
| [Dashboard Guide](../30-user-guides/dashboard-guide.md) | Dashboard v2.0 指南 |

---

> **本文档版本**: v10.0.0  
> **最后更新**: 2026-03-25  
> **维护者**: @Prime
