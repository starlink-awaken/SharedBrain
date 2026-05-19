---
Type: Document
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS — 场景与功能全景图

> **文档定位**: Historical capability panorama (M6 / Ecosystem Launch snapshot)  
> **架构**: 联邦主权操作系统 (Omni-Sovereign OS)  
> **状态**: Epoch Omega — Phase 4 完成

---

## 📋 目录

1. [系统架构概览](#一系统架构概览)
2. [核心场景](#二核心场景)
3. [功能模块详解](#三功能模块详解)
4. [CLI 命令全集](#四cli-命令全集)
5. [应用场景矩阵](#五应用场景矩阵)

---

## 一、系统架构概览

### 1.1 分层架构

```
┌─────────────────────────────────────────────────────────────┐
│                    应用层 (Application)                      │
│         CLI / Web Dashboard / SDK / Plugins                  │
├─────────────────────────────────────────────────────────────┤
│                   业务器官层 (D-Organs)                       │
│  D-Execution  D-Memory  D-Economy  D-Gateway  D-Immunity    │
│  D-Genesis    D-Governance  D-Harvest  D-Monitoring  ...    │
├─────────────────────────────────────────────────────────────┤
│                  微内核层 (Z-Microkernel)                     │
│           路由 / 协议 / 安全 / 资源调度                        │
├─────────────────────────────────────────────────────────────┤
│                   核心法则层 (Z-Core)                         │
│           SOUL 宪法 / L0-Genome / 法律引擎                    │
├─────────────────────────────────────────────────────────────┤
│                   生命种子层 (Z-Spore)                        │
│           DNA / 自举 / 演化 / 遗传                            │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 核心概念

| 概念 | 描述 |
|------|------|
| **BOS-URI** | `bos://domain/resource/action` 统一资源寻址协议 |
| **EU** | Energy Unit，系统内能量/资源计量单位 |
| **Agent** | 自治执行单元，拥有身份、信誉、经济账户 |
| **Swarm** | 联邦节点集群，支持 P2P 发现与共识 |
| **Organ** | 业务领域模块（类比生物器官） |
| **SOUL** | 数字生命宪法，不可变公理与价值观 |

### 1.3 能力成熟度视图

当前更准确的产品化理解是：SharedBrain 的**运行时主链**已经清晰形成——**CLI → daemon / control plane → BOS-URI routing → execution / swarm / workers**。其余平面围绕这条主链展开，但成熟度并不相同；尤其是 frontend、demo 与其他实验性 surface，不应被解读为与 runtime core 同等级。

#### 五级成熟度模型

`core` → `mature` → `usable-but-narrow` → `emerging` → `experimental`

#### 当前能力地图

| 能力链路 | 成熟度 | 当前定位 |
|----------|--------|----------|
| CLI | **core** | 系统的首要操作面，命令覆盖广，适合作为默认入口 |
| daemon / control plane | **core** | 稳定运行时入口，负责生命周期、调度与监督 |
| BOS URI routing | **core** | 统一寻址与跨域调用协议，是系统的 canonical contract |
| execution / swarm / workers | **core** | 工作流、Agent 执行、分布式协作的主执行底座 |
| federation / mesh / gateway | **mature** | 联邦路由与网关能力较强，但更大范围 mesh 愿景仍在推进中 |
| memory / knowledge / harvest | **mature** | 记忆、知识整合、采集链路已经是平台真实能力 |
| economy / resource governance | **mature** | EU 与资源治理进入运行时，不只是概念性层面 |
| immunity / security / audit | **mature** | 自愈、隔离、审计与安全控制已经形成明确系统功能 |
| governance / approvals | **usable-but-narrow** | 宪法化治理与审批存在，但集中在特定治理流与控制点 |
| observability / dashboard | **usable-but-narrow** | 观测链路可用，但 dashboard / topology surface 成熟度低于核心运行时 |
| continuity / session | **emerging** | session、sync、migration、recovery 已成形为 plane，但仍属持续建设带 |
| extensions / plugins / MCP | **emerging** | 扩展与 MCP 是重要生态方向，当前深度与一致性仍不均衡 |
| frontend / demos / experimental surfaces | **experimental** | 前端、demo、体验性 surface 用于展示与探索，不代表 runtime core 已同等固化 |

---

## 二、核心场景

### 场景 1: 联邦多节点协作
**描述**: 跨地域的多节点组成联邦，共享知识与任务

**功能点**:
- P2P 节点发现与连接
- 联邦路由与消息传递
- 跨节点知识同步 (CRDT)
- 联邦经济结算

**CLI**:
```bash
bos federation connect node_789 --endpoint https://node789.example.com
bos federation route node_789 --envelope "msg"
bos federation status
```

---

### 场景 2: 自愈与免疫
**描述**: 系统故障自动检测、诊断、修复

**功能点**:
- 异常检测 (Anomaly Detection)
- 故障模式识别
- 自动修复执行
- 免疫补丁联邦广播
- 跨节点协同防御

**CLI**:
```bash
bos heal status          # 查看自愈状态
bos heal run             # 执行自愈
bos heal history         # 查看历史
bos immunity status      # 免疫状态
bos immunity quarantine agent_123 --reason "Suspicious"
```

---

### 场景 3: 经济系统与资源管理
**描述**: AMM 驱动的资源定价与分配

**功能点**:
- EU (能量单位) 账户管理
- AMM 自动做市商定价
- 任务资源预算
- 信誉系统
- 市场订单簿

**CLI**:
```bash
bos economy balance              # 查看余额
bos economy market --json        # 市场深度
bos economy transfer --to node_2 --amount 100
```

---

### 场景 4: 知识采集与整合
**描述**: 自动化的知识采集、处理、存储、检索

**功能点**:
- 网络内容采集 (D-Harvest)
- 知识图谱构建 (FactGraph)
- 语义搜索 (Semantic Search)
- 跨域知识关联
- 个人记忆沉淀 (HoloMemory)

**CLI**:
```bash
bos harvest url https://example.com/article
bos knowledge search "quantum computing"
bos memory recall --query "project ideas"
```

---

### 场景 5: 多 Agent 任务编排
**描述**: 复杂的分布式任务分解与执行

**功能点**:
- 任务分解 (Task Decomposition)
- Swarm 编排
- 角色扮演 (@Builder/@Devil/@Sage)
- 共识审议
- 工作流管理

**CLI**:
```bash
bos workflow list
bos workflow recommend deadline
bos swarm status
bos committee deliberate --topic "architecture_change"
```

---

### 场景 6: 可解释 AI 决策
**描述**: 所有 AI 决策可追溯、可解释

**功能点**:
- 决策路径记录
- SHAP-like 分析
- 决策可视化
- 审计日志

**CLI**:
```bash
bos xai explain DEC-1234567890-abc123
bos xai history --type anomaly
bos xai audit --last 24h
```

---

### 场景 7: 隐私保护与联邦学习
**描述**: 数据不出域的分布式 AI 训练

**功能点**:
- 差分隐私 (DP-SGD)
- 同态计算
- 零知识证明
- 联邦模型聚合

---

### 场景 8: 边缘计算部署
**描述**: 轻量级节点在资源受限环境运行

**功能点**:
- 256MB 内存足迹
- 离线运行能力
- 间歇性同步
- 边缘自治

---

### 场景 9: 插件生态系统
**描述**: 开发者扩展系统功能

**功能点**:
- Plugin SDK
- 官方插件 (Slack/GitHub/Notion/AWS/Metrics)
- 插件市场
- 热插拔机制

**CLI**:
```bash
bos plugin install ./my-plugin
bos plugin list
bos plugin publish ./my-plugin --out ./my-plugin.bosplug
```

---

### 场景 10: 实时观测与拓扑可视化
**描述**: 系统状态的实时监控与可视化

**功能点**:
- 神经拓扑图 (Neuro-Viz)
- 实时脉冲流 (Pulse Stream)
- 3D 拓扑渲染
- 告警与通知

**CLI**:
```bash
bos monitor                    # 启动监控看板
bos pulse --limit 100          # 查看脉冲流
bos status --watch             # 实时状态
```

---

## 三、功能模块详解

### 3.1 D-Execution (执行域)
**职责**: 任务调度、Swarm 编排、工作流管理

| 子功能 | 描述 |
|--------|------|
| Task Scheduler | 任务调度与优先级管理 |
| Swarm Orchestrator | 分布式 Swarm 编排 |
| Workflow Engine | 工作流定义与执行 |
| Avatar Manager | AI Avatar 生命周期管理 |
| Sandbox | 安全沙箱执行环境 |

---

### 3.2 D-Memory (记忆域)
**职责**: 知识存储、语义搜索、记忆检索

| 子功能 | 描述 |
|--------|------|
| HoloMemory | 个人全息记忆存储 |
| FactGraph | 知识图谱管理 |
| Semantic Index | 语义索引与搜索 |
| Episodic Memory | 情景记忆 (时间线) |
| Memory Sifter | 记忆整理与归档 |

---

### 3.3 D-Economy (经济域)
**职责**: 资源定价、交易、结算

| 子功能 | 描述 |
|--------|------|
| AMM Engine | 自动做市商定价 |
| EU Ledger | EU 账户与账本 |
| Reputation System | 信誉评分系统 |
| Market Maker | 市场深度管理 |
| Budget Manager | 任务预算管理 |

---

### 3.4 D-Gateway (网关域)
**职责**: 网络通信、联邦路由、API 网关

| 子功能 | 描述 |
|--------|------|
| P2P Discovery | 点对点节点发现 |
| Federation Router | 联邦路由 |
| MCP Server | Model Context Protocol |
| HTTP API | RESTful API 网关 |
| WebSocket | 实时通信 |

---

### 3.5 D-Immunity (免疫域)
**职责**: 安全防护、故障自愈、威胁检测

| 子功能 | 描述 |
|--------|------|
| Anomaly Detector | 异常检测引擎 |
| Self-Healing | 自动修复引擎 |
| Threat Scanner | 威胁扫描 |
| Quarantine | 隔离机制 |
| Patch Broadcast | 补丁联邦广播 |

---

### 3.6 D-Genesis (创世纪)
**职责**: 系统自举、演化、生命周期管理

| 子功能 | 描述 |
|--------|------|
| Bootstrap | 系统自举 |
| Evolution Engine | 演化引擎 |
| Life Cycle | 生命周期管理 |
| DNA Manager | 遗传信息管理 |

---

### 3.7 D-Governance (治理域)
**职责**: 角色管理、审批、合规

| 子功能 | 描述 |
|--------|------|
| Role Manager | 角色管理 (@Builder/@Devil/@Sage) |
| Approval Queue | 审批队列 |
| Policy Enforcer | 策略执行 |
| Compliance | 合规检查 |
| Emergency Stop | 紧急停止 |

---

### 3.8 D-Harvest (采集域)
**职责**: 内容采集、处理、入库

| 子功能 | 描述 |
|--------|------|
| Web Scraper | 网页采集 |
| Content Parser | 内容解析 |
| Data Source Manager | 数据源管理 |
| Feed Aggregator | 聚合源管理 |

---

### 3.9 D-KnowledgeIntegration (知识整合域)
**职责**: 知识处理、关联、推理

| 子功能 | 描述 |
|--------|------|
| Fact Extractor | 事实提取 |
| Entity Linker | 实体关联 |
| Inference Engine | 推理引擎 |
| Cross-Domain Linker | 跨域关联 |

---

### 3.10 D-Logos (文档域)
**职责**: 文档生成、验证、治理

| 子功能 | 描述 |
|--------|------|
| Doc Generator | 文档生成 |
| Context Compiler | 上下文编译 |
| ADR Manager | 架构决策记录 |
| Metadata Auditor | 元数据审计 |

---

### 3.11 D-Monitoring (监控域)
**职责**: 观测、告警、追踪

| 子功能 | 描述 |
|--------|------|
| Metrics Collector | 指标采集 |
| Alert Engine | 告警引擎 |
| Distributed Tracing | 分布式追踪 |
| Topology Visualizer | 拓扑可视化 |
| Dashboard | 监控看板 |
| SLO Manager | SLO 管理 |

---

### 3.12 D-Excretion (排泄域)
**职责**: 垃圾回收、数据清理、归档

| 子功能 | 描述 |
|--------|------|
| Garbage Collector | 垃圾回收 |
| Data Cleaner | 数据清理 |
| Archiver | 归档管理 |
| Temp File Manager | 临时文件管理 |

---

### 3.13 D-Voice (语音域)
**职责**: 语音输入/输出、会话管理

| 子功能 | 描述 |
|--------|------|
| STT | 语音转文字 |
| TTS | 文字转语音 |
| Session Manager | 多设备会话同步 |
| Voice Pipeline | 语音处理流水线 |

---

### 3.14 D-Cloud (云域)
**职责**: 云资源管理、混合云部署

| 子功能 | 描述 |
|--------|------|
| Cloud Provisioner | 云资源供应 |
| Multi-Cloud Manager | 多云管理 |
| Hybrid Deploy | 混合云部署 |

---

### 3.15 D-Continuity (连续性域)
**职责**: 灾备、持久化、状态恢复

| 子功能 | 描述 |
|--------|------|
| Backup Manager | 备份管理 |
| State Recovery | 状态恢复 |
| Disaster Recovery | 灾备 |

---

### 3.16 D-Extension (扩展域)
**职责**: 插件系统、外部集成

| 子功能 | 描述 |
|--------|------|
| Plugin Manager | 插件管理 |
| Extension Loader | 扩展加载 |
| API Bridge | 外部 API 桥接 |

---

## 四、CLI 命令全集

### 4.1 系统管理

| 命令 | 功能 |
|------|------|
| `bos init` | 初始化本地生命种子 |
| `bos doctor` | 系统健康诊断 |
| `bos status` | 查看系统状态 |
| `bos version` | 版本信息 |
| `bos migrate` | 数据迁移 |

### 4.2 守护进程

| 命令 | 功能 |
|------|------|
| `bos daemon start` | 启动守护进程 |
| `bos daemon stop` | 停止守护进程 |
| `bos daemon status` | 查看状态 |
| `bos daemon restart` | 重启守护进程 |

### 4.3 联邦管理

| 命令 | 功能 |
|------|------|
| `bos federation connect` | 连接节点 |
| `bos federation disconnect` | 断开节点 |
| `bos federation status` | 联邦状态 |
| `bos federation route` | 路由消息 |
| `bos federation ping` | 节点探测 |

### 4.4 经济管理

| 命令 | 功能 |
|------|------|
| `bos economy balance` | 查看余额 |
| `bos economy market` | 市场深度 |
| `bos economy transfer` | 转账 |
| `bos economy history` | 交易历史 |

### 4.5 记忆与知识

| 命令 | 功能 |
|------|------|
| `bos memory recall` | 记忆检索 |
| `bos memory store` | 存储记忆 |
| `bos knowledge search` | 知识搜索 |
| `bos knowledge graph` | 知识图谱 |

### 4.6 采集

| 命令 | 功能 |
|------|------|
| `bos harvest url` | 采集URL |
| `bos harvest feed` | 采集RSS |
| `bos harvest status` | 采集状态 |

### 4.7 免疫与自愈

| 命令 | 功能 |
|------|------|
| `bos immunity status` | 免疫状态 |
| `bos immunity quarantine` | 隔离节点 |
| `bos heal status` | 自愈状态 |
| `bos heal run` | 执行自愈 |
| `bos heal history` | 自愈历史 |

### 4.8 监控

| 命令 | 功能 |
|------|------|
| `bos monitor` | 监控看板 |
| `bos pulse` | 脉冲流 |
| `bos metrics` | 指标查询 |
| `bos alerts` | 告警管理 |

### 4.9 工作流与任务

| 命令 | 功能 |
|------|------|
| `bos workflow list` | 策略列表 |
| `bos workflow thinking` | 思维路径列表 |
| `bos workflow recommend <constraint>` | 推荐执行策略 |
| `bos workflow report` | 当前策略摘要 |
| `bos task list` | 任务列表 |
| `bos task status` | 任务状态 |

### 4.10 角色与治理

| 命令 | 功能 |
|------|------|
| `bos roles list` | 角色列表 |
| `bos roles possess` | 扮演角色 |
| `bos governance approve` | 审批管理 |
| `bos governance emergency-stop` | 紧急停止 |

### 4.11 AI 助手 (v8.0.0+)

| 命令 | 功能 |
|------|------|
| `bos assistant "query"` | 自然语言查询 |
| `bos assistant --interactive` | 交互模式 |
| `bos xai explain <id>` | 解释决策 |
| `bos xai audit` | 审计日志 |

### 4.12 插件管理 (M6)

| 命令 | 功能 |
|------|------|
| `bos plugin list` | 插件列表 |
| `bos plugin install` | 安装插件 |
| `bos plugin remove` | 卸载插件 |
| `bos plugin search` | 搜索插件 |
| `bos plugin info` | 查看插件详情 |
| `bos plugin publish` | 打包插件 |

---

## 五、应用场景矩阵

### 5.1 按用户角色

| 角色 | 主要场景 | 核心命令 |
|------|----------|----------|
| **系统管理员** | 部署、监控、故障恢复 | `daemon`, `doctor`, `heal`, `monitor` |
| **开发者** | 插件开发、API集成 | `plugin`, `sdk`, `workflow` |
| **数据分析师** | 知识采集、分析 | `harvest`, `knowledge`, `memory` |
| **安全运维** | 威胁检测、免疫管理 | `immunity`, `quarantine`, `xai` |
| **终端用户** | 自然语言交互 | `assistant` |

### 5.2 按部署模式

| 模式 | 场景特点 | 核心功能 |
|------|----------|----------|
| **单节点** | 个人使用、开发测试 | 完整功能，本地执行 |
| **联邦节点** | 多节点协作 | P2P、联邦路由、共识 |
| **边缘节点** | 资源受限环境 | 轻量级、离线优先 |
| **云端节点** | 企业级部署 | 高可用、弹性扩展 |

### 5.3 按业务领域

| 领域 | 典型应用 | 涉及的 Organs |
|------|----------|---------------|
| **AI 工作流** | Agent 编排、任务自动化 | D-Execution, D-Memory, D-KnowledgeIntegration |
| **知识管理** | 知识库、搜索引擎 | D-Harvest, D-KnowledgeIntegration, D-Memory |
| **监控系统** | APM、可观测性 | D-Monitoring, D-Immunity |
| **安全防御** | 威胁检测、响应 | D-Immunity, D-Governance |
| **资源调度** | 任务调度、负载均衡 | D-Execution, D-Economy |
| **数据集成** | ETL、数据管道 | D-Harvest, D-Execution |

---

## 附录

### A. 版本演进

| 版本 | 里程碑 | 核心特性 |
|------|--------|----------|
| v1.0-7.0 | Alpha/Beta | 基础框架、单节点 |
| v8.0.0 | OMEGA | 联邦主权、自愈、XAI |
| v10.0.0 | NEXT | 语义缓存、加密、分布式状态 |
| M6 | Ecosystem | 插件SDK、5官方插件 |

### B. 相关文档

- [docs/archive/root_cleanup_20260428/SOUL.md](docs/archive/root_cleanup_20260428/SOUL.md) — 数字生命宪法
- [AGENTS.md](AGENTS.md) — Agent 操作协议
- [ARCHITECTURE.md](ARCHITECTURE.md) — 架构详述
- [M6_RELEASE_NOTES.md](analysis/milestones/M6_RELEASE_NOTES.md) — M6 发布说明
