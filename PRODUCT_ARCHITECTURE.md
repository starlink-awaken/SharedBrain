---
Type: LeafNavigator
Status: ACTIVE
Layer: L1
Domain: repo-root/product
Updated: 2026-05-17
Summary: Product architecture narrative for SharedBrain, preserving the runtime-core truth seams, subsystem framing, and product-level topology routes.
Decision: architecture-semantic-layer-contract-v1
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# SharedBrain B-OS 产品架构梳理

> **产品基线**: v10.x 运行时主线（具体发布版本见 `version.json`） | **刷新日期**: 2026-05-15
> **成熟度提醒**: 当前最成熟的是 runtime core 主链（CLI → daemon / control plane → BOS-URI routing → execution / swarm / workers）；frontend、demo 等 surface 仍处于较低成熟度。

---

## 📋 产品定位

### 一句话定义
**SharedBrain B-OS** 是 Workspace / DigitalBrainOS family umbrella 内的 **trusted runtime control plane**：承接默认任务入口、治理执行路径、result-home 与 operator-facing evidence loop。

### 生态定位（当前主定义）
**SharedBrain** 当前的产品角色不是“吞并一切的超级应用”，而是 **Workspace ecosystem control plane + Agent OS Runtime Console**：在 Workspace / **DigitalBrainOS family umbrella** 中承担 **trusted runtime control plane** 的职责，负责运行时内核、治理控制面与 operator-facing runtime console。它负责 family hierarchy truth、承接 family → SharedBrain 的 **one way in** narrative handoff，并收束 operator 默认入口上的 **result-home** 与 evidence loop，而不是替代所有外部能力系统。

在下一阶段，SharedBrain 进一步被定义为 **family-aware runtime console**：它不是 family umbrella，也不是任一 substrate 本身，而是把 family narrative 落到可执行 runtime path 的受治理阶段。换句话说，SharedBrain 负责 **one-way-in handoff**，让用户从 family entry 落到 runtime console，再把工作路由给 agentmesh / Agora / KOS / MetaOS / eCOS / Forge / bos-skill-cli 等 sibling systems，并把结果带回 **result-home and evidence loop**，而不是停在 stdout 或 subsystem 边界。

再下一阶段，SharedBrain 需要明确成为 family 的 **operator home**。这意味着它不仅负责 runtime-stage truth，还必须定义 **result-home object** truth：当一次研究、执行、审批或观察结束后，结果、evidence、approval、memory、review 需要附着在一个可回顾对象上，而不是散落在不同工具边界。这个 operator home 还必须支持 **continue / recall / review loop**，让用户能回来继续工作、回顾历史、解释证据，而不是每次都从工具入口重新开始。

在此之上，SharedBrain 当前的 **flagship research journey** 不是替换 runtime-core first-success 的 activation chain，而是 activation 之后的第一条 **family-complete scenario**。用户仍然先通过 `bin/bos init` / `bin/bos doctor` / `bin/bos daemon start` / `bin/bos task submit` 进入 runtime-home；随后 research、memory、approval 与 result-home 才在这条旗舰旅程里收束成正式主链。当前批准的 primary chain 是 `minerva + sophia + kronos + SSOT`，而 `Agora` / `gateway` / MCP / plugin / federation` 保持为 supporting routing or growth surfaces。

| 项目 | 生态角色 |
|------|----------|
| **DigitalBrainOS** | 战略母体 / family umbrella |
| **SharedBrain** | trusted runtime control plane |
| **KOS** | knowledge substrate |
| **Agora** | service convergence layer |
| **gateway** | ingress / connectivity surface |
| **agentmesh** | agent scheduling substrate |
| **MetaOS** | cognitive-method system |
| **eCOS** | environment / execution method system |
| **Forge** | tool foundry / asset system |
| **bos-skill-cli** | skill packaging and distribution surface |

当前阶段唯一主旗舰 surface 是 **Agent OS Runtime Console**。这意味着 SharedBrain 先聚焦统一 capability map、control-plane verbs、operator journey 与治理入口，并明确 **runtime core** 与 **growth surfaces** 的边界，而不是并行孵化多个产品入口。

下一轮主旗舰 journey 不再只是解释“有哪些能力”，而是定义 family-aware operator journey：

1. family entry 给出总叙事
2. SharedBrain runtime console 以 CLI / daemon / BOS-URI / task-results-pulse 主链承接默认 first hop
3. MCP / plugin / federation 作为 explicit growth surfaces 按需接入，sibling systems 执行各自的 substrate / service / method 工作
4. SharedBrain 回收 evidence、approval、memory 与 review，闭合 **result-home and evidence loop**

### 核心价值主张
| 传统 AI 系统 | B-OS |
|-------------|------|
| 单体架构 | 微内核 + 器官式架构 |
| 中心化控制 | 联邦 P2P 网络 |
| 临时知识 | 持久化知识图谱 |
| 人工更新 | 自我进化 |
| 固定成本 | 动态 EU 经济 |
| 边界防护 | 免疫系统 |

---

## 🏗️ 整体架构（runtime control-plane topology）

```mermaid
flowchart TB
    CLI[CLI / bin-bos]
    Daemon[Daemon / control plane]
    Router[BOS-URI routing]
    Execution[Execution / swarm / workers]
    Results[Result-home / results / pulse]
    Growth[MCP / plugin / federation]

    CLI --> Daemon --> Router --> Execution --> Results
    Router -. opt-in .-> Growth
```

### 层次职责

| 层级 | 名称 | 职责 | 对应代码 |
|------|------|------|----------|
| Runtime core | CLI / daemon / results loop | 默认 first-success 与 operator journey | `bin/`, `nucleus/Z-Microkernel/` |
| Routing substrate | Z-Microkernel | 路由、协调、消息总线 | `nucleus/Z-Microkernel/` |
| Governance / law | Z-Core | 治理法律、战略意图 | `nucleus/Z-Core/` |
| Genome / seed | Z-Spore | DNA 公理、原型库、引擎 | `nucleus/Z-Spore/` |
| Capability domains | D-Domains (器官) | 业务功能子系统 | `organs/D-*/` |
| Growth surfaces | MCP / plugin / federation | 对外扩展与生态接入，非 runtime core | `bin/bos_cli/mcp_cmd.py`, `docs/01-users/03-guides/role-ecosystem-packaging.md` |

---

## ✅ Runtime truth seams（当前默认真相）

### runtime core default path

当前推荐的 operator 默认路径不是 frontend/demo，而是 **runtime core default path**：

```text
bin/bos init
→ bin/bos doctor
→ bin/bos daemon start
→ bin/bos task submit --intent "..."
→ bin/bos task status <task_id>
→ bin/bos results show <task_id>
→ bin/bos pulse --follow
```

如果任务被角色策略拦截，则进入 canonical **task → approval** 分支，而不是重试任务：

```text
bin/bos approval guide
→ bin/bos approval doctor
→ bin/bos approval pending --limit 10
→ bin/bos approval show <proposal_id>
→ bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

### Memory default wiring

记忆层默认接线已经收敛到 `UnifiedMemoryAPI` 的共享工厂：

- `get_default_unified_memory_api()`：runtime 默认共享实例
- `build_default_unified_memory_api()`：为测试/隔离流程创建新实例
- `reset_default_unified_memory_api()`：清理默认单例，主要用于测试

同步查询默认走 `query_sync(...)`，这是 execution / microkernel 集成所依赖的同步契约：

```python
from organs.D_Memory.organs.unified_memory_api import get_default_unified_memory_api

api = get_default_unified_memory_api()
result = api.query_sync("current runtime path", limit=5)
```

### BOS-URI `_control_plane` / fallback matrix

- `bos://execution/*`：`session_auto_attach_and_gate`
- 其他 `bos://*`：`passthrough_only`
- 只有 `bos://execution/swarm/governance_action` 允许 unresolved fallback

这意味着 `_control_plane` 不是所有 URI 的通用 gate；execution slice 会自动附着 session 并进入治理 gate，其他 URI 只有显式传入 `_control_plane` 时才会透传。

---

## 🔬 核心组件详解

### 1. Z-Spore (生命种子层)

**定位**: 系统的"基因"，定义系统是什么

```
nucleus/Z-Spore/
├── dna/              # DNA 公理（不可变）
├── archetypes/       # 原型库（模板）
└── engine/           # 核心引擎
```

**关键概念**:
- **DNA**: 系统常量和公理，如物理法则般稳定
- **Archetypes**: Worker、Tool、Cell、Organ 的原型模板
- **Engine**: 自举和演化引擎

**产品价值**: 确保系统的一致性和可演化性

---

### 2. Z-Core (绝对集权层)

**定位**: 系统的"神经系统"，制定规则和战略

```
nucleus/Z-Core/
├── L0-Genome/        # 天道层（元规则）
├── L1-Intent/        # 愿景层（战略）
└── L2-Law/           # 治理层（法律）
```

**关键概念**:
- **L0-Genome**: 最基础的规则，极少修改
- **L1-Intent**: 战略意图文档，指导发展方向
- **L2-Law**: 可演化的治理规则

**产品价值**: 提供治理框架和战略方向

---

### 3. Z-Microkernel (微内核层)

**定位**: 系统的"脊髓"，负责路由和协调

```
nucleus/Z-Microkernel/
├── facades/          # 外观模式（跨层接口）
├── organs/           # 内核器官
│   ├── base_membrane.py    # 基类膜
│   ├── config_manager.py   # 配置管理
│   └── syscall_gateway.py  # 系统调用网关
└── orchestrator/     # 编排器
```

**关键概念**:
- **BOS-URI**: `bos://domain/resource/action` 统一寻址
- **Symphony Bus**: 消息总线，组件间通信
- **BaseMembrane**: 所有器官的基类，提供标准接口

**产品价值**: 解耦组件，实现松耦合架构

---

### 4. D-Domains (器官层)

**定位**: 系统的"器官"，每个负责特定功能

#### D-Execution (执行任务)
- **职责**: 任务执行、Worker 管理、沙箱
- **场景**: 运行代码、执行命令、处理任务
- **类比**: 肌肉系统

#### D-Memory (记忆)
- **职责**: 知识存储、检索、图谱管理
- **场景**: 持久化结果、语义搜索、知识关联
- **类比**: 大脑记忆

#### D-Economy (经济)
- **职责**: EU (Energy Unit) 管理、资源定价
- **场景**: 任务定价、资源交易、奖励分配
- **类比**: 新陈代谢

#### D-Immunity (免疫)
- **职责**: 安全审计、威胁检测、隔离
- **场景**: 代码审查、异常检测、访问控制
- **类比**: 免疫系统

#### D-Genesis (创世纪)
- **职责**: 系统自举、演化、原型蒸馏
- **场景**: 系统启动、组件进化、版本升级
- **类比**: 细胞分裂

#### D-Gateway (网关)
- **职责**: P2P 通信、联邦网络、外部接入
- **场景**: 节点发现、消息路由、跨节点通信
- **类比**: 神经系统

#### D-Harvest (采集)
- **职责**: 数据收集、知识萃取、Source 管理
- **场景**: 网页抓取、数据导入、知识提取
- **类比**: 感官系统

#### D-Governance (治理)
- **职责**: 角色管理、策略执行、审计
- **场景**: 权限控制、合规检查、决策记录
- **类比**: 治理机构

#### D-Monitoring (监控)
- **职责**: 拓扑监控、指标收集、告警
- **场景**: 健康检查、性能监控、故障检测
- **类比**: 感知系统

#### D-KnowledgeIntegration (知识整合)
- **职责**: 语义搜索、FactGraph 推理、知识融合
- **场景**: 跨源知识关联、概念提取、知识图谱构建
- **类比**: 大脑皮层联合区

#### D-Logos (文档治理)
- **职责**: 文档真实性审计、上下文编译、元验证
- **场景**: 文档一致性检查、知识完整性保障
- **类比**: 认知自省系统

#### D-Cloud (云服务)
- **职责**: 多租户管理、计费结算、API 网关
- **场景**: SaaS 部署、用量计费、租户隔离
- **类比**: 对外服务窗口

#### D-Extension (扩展)
- **职责**: 插件加载、沙箱执行、Manifest 管理
- **场景**: 第三方集成、能力热扩展、安全隔离运行
- **类比**: 外骨骼工具系统

#### D-Intelligence (智能引擎)
- **职责**: 感知验证、LLM 编排、认知推理
- **场景**: 多模态输入处理、意图理解、智能决策
- **类比**: 高级认知中枢

#### D-Harness (测试治具)
- **职责**: 集成测试框架、场景模拟、基准评测
- **场景**: 自动化验证、性能基准、回归测试
- **类比**: 质量检测系统

#### D-Voice (语音)
- **职责**: 语音会话管理、STT/TTS 集成
- **场景**: 语音交互、多模态输入
- **类比**: 语言中枢

#### D-Excretion (代谢清理)
- **职责**: 归档管理、知识蒸馏、垃圾回收
- **场景**: 过期数据清理、知识压缩、存储优化
- **类比**: 排泄系统

---

## 🔄 数据流架构

```mermaid
flowchart LR
    subgraph "输入"
        Intent[用户意图]
        API[API 调用]
        Schedule[定时任务]
    end
    
    subgraph "处理"
        Parse[意图解析]
        Plan[任务规划]
        Route[路由分配]
        Execute[执行]
    end
    
    subgraph "输出"
        Store[结果存储]
        Index[知识索引]
        Notify[通知]
    end
    
    Intent --> Parse --> Plan --> Route --> Execute --> Store --> Index
    API --> Parse
    Schedule --> Plan
    Execute --> Notify
```

### 关键流程

1. **意图驱动**: 用户提交自然语言意图，系统自动规划执行
2. **BOS-URI 路由**: 所有内部通信通过 BOS-URI 寻址
3. **知识沉淀**: 执行结果自动存入知识图谱
4. **经济激励**: EU 系统奖励有价值的贡献

---

## 🌐 联邦与增长面边界

```mermaid
flowchart TB
    subgraph "Federation growth surface"
        Node1[Node A<br/>本地存储<br/>本地 Worker]
        Node2[Node B<br/>本地存储<br/>本地 Worker]
        Node3[Node C<br/>本地存储<br/>本地 Worker]
        
        Node1 <-->|P2P Protocol| Node2
        Node2 <-->|P2P Protocol| Node3
        Node3 <-->|P2P Protocol| Node1
    end
    
    subgraph "共享资源"
        Knowledge[知识共享]
        Tasks[任务分发]
        EU[EU 交易]
    end
    
    Node1 --> Knowledge
    Node2 --> Knowledge
    Node3 --> Knowledge
```

### 联邦特性
- **增长面而非默认主链**: federation 不定义 runtime core first-success
- **知识共享**: 节点间共享知识图谱
- **任务分发**: 跨节点分发任务
- **EU 流通**: 跨节点的经济系统

---

## 💰 经济系统 (EU)

```mermaid
flowchart LR
    User[用户] -->|消费| Task[任务执行]
    Task -->|奖励| User
    
    User -->|提供| Worker[Worker 服务]
    Worker -->|收益| User
    
    User -->|分享| Knowledge[知识分享]
    Knowledge -->|奖励| User
    
    subgraph "Nectar Market"
        Buy[购买 EU]
        Sell[出售 EU]
    end
    
    User --> Buy
    Sell --> User
```

### EU 流向
| 场景 | 消费 EU | 赚取 EU |
|------|---------|---------|
| 提交任务 | ✓ | |
| 运行 Worker | | ✓ |
| 分享知识 | | ✓ |
| 存储数据 | ✓ | |

---

## 🛡️ 安全架构

```mermaid
flowchart TB
    Request[请求] --> Auth{认证}
    Auth -->|失败| Reject1[拒绝]
    Auth -->|通过| AuthZ{授权}
    
    AuthZ -->|拒绝| Reject2[拒绝]
    AuthZ -->|允许| Validate{输入验证}
    
    Validate -->|失败| Reject3[拒绝]
    Validate -->|通过| RateLimit{限流}
    
    RateLimit -->|超限| Reject4[拒绝]
    RateLimit -->|通过| Threat{威胁检测}
    
    Threat -->|威胁| Quarantine[隔离]
    Threat -->|安全| Execute[执行]
    
    Execute --> OutputValidate{输出验证}
    OutputValidate -->|失败| Sanitize[净化]
    OutputValidate -->|通过| Response[返回]
    Sanitize --> Response
```

### 安全层
1. **认证**: 身份验证
2. **授权**: 权限检查 (D-Governance)
3. **输入验证**: 数据校验 (D-Immunity)
4. **限流**: 防止滥用 (D-Economy)
5. **威胁检测**: 恶意代码检测 (D-Immunity)
6. **沙箱**: 隔离执行 (D-Execution)

---

## 🎯 用户场景

### 场景 1: 新用户 / operator first-success
```bash
bin/bos init
bin/bos doctor
bin/bos daemon start
bin/bos task submit --intent "分析 sales.csv 并生成图表" --yes
bin/bos results show <task_id>
bin/bos pulse --follow
```

### 场景 2: 平台 / 审批治理操作者
```bash
bin/bos approval guide
bin/bos approval doctor
bin/bos approval pending --limit 10
bin/bos approval show <proposal_id>
bin/bos approval submit <proposal_id> --approver you --reason "looks good"
```

### 场景 3: builder first-MCP 增长面
```bash
bos mcp start
bos mcp status
# handoff: docs/02-developers/03-api/66-mcp-resources-and-prompts.md
```

---

## 📊 竞品对比

| 维度 | B-OS | AutoGPT | LangChain | Kubernetes |
|------|------|---------|-----------|------------|
| 架构 | 微内核+器官 | 单体 | 库/框架 | 容器编排 |
| 智能体 | 原生 swarm | 单智能体 | 需自行构建 | 无 |
| 知识 | 内置图谱 | 临时 | 外部依赖 | 无 |
| 经济 | EU 内置 | 无 | 无 | 无 |
| 联邦 | P2P 原生 | 无 | 无 | 中心化 |
| 进化 | 自进化 | 手动 | 手动 | 手动 |

---

## 🚀 演进路线图

### 当前产品基线 (v10.x runtime mainline)
- ✅ runtime core default path
- ✅ 15+ D-Domains
- ✅ result-home / evidence loop
- ✅ explicit growth-surface boundary（MCP / plugin / federation）
- ✅ EU 经济系统

### 近期 (v11.x)
- 🔄 增强 D-Intelligence
- 🔄 改进 UI/UX
- 🔄 更多连接器

### 远期 (v12.x)
- 🔮 自主演化
- 🔮 跨链互操作
- 🔮 量子安全

---

## 📚 相关文档

- [系统架构](docs/02-developers/02-architecture/system-architecture.md)
- [核心概念](docs/01-users/02-core-concepts/key-concepts.md)
- [什么是 B-OS](docs/01-users/02-core-concepts/what-is-sharedbrain.md)
- [架构图](docs/_assets/diagrams/)

---

## 🗺️ 位置与职责

本页位于仓库根目录，承担 SharedBrain 的产品架构叙事：用产品语言解释分层模型、运行时主链、核心子系统、联邦/经济/安全/用户场景等整体图景。

它保留 runtime truth seams 作为当前默认真相，但不替代更细粒度的 API、运维、用户 onboarding 或能力地图文档。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|---|---|---|
| `PRODUCT_ARCHITECTURE.md` | 产品架构总叙事 | 需要理解 SharedBrain 产品级架构与 runtime 主链时 |
| `FEATURES_OVERVIEW.md` | 历史能力全景 / panorama | 需要查看更宽的能力面与历史表达时 |
| `docs/01-users/02-core-concepts/product-capability-map.md` | 当前能力族与成熟度地图 | 需要按能力族/入口路由时 |
| `docs/20-architecture/README.md` | 架构文档入口 | 需要进入更细的架构专题时 |
| `docs/02-developers/02-architecture/system-architecture.md` | 开发者架构细节 | 需要工程实现视角时 |

## ✍️ 操作规范

- 保持本页为产品架构 narrative，不把它改写成 CLI 手册、API 参考或 implementation plan。
- `## ✅ Runtime truth seams（当前默认真相）` 必须与当前运行时主链保持一致：优先描述 `CLI → daemon / control plane → BOS-URI routing → execution / swarm / workers`。
- 不要把 frontend、demo 或其他低成熟度 surface 写成与 runtime core 同等级默认路径。

## 🔗 依赖关系

- 依赖于：`version.json`、`docs/01-users/02-core-concepts/product-capability-map.md`、`docs/20-architecture/README.md`
- 被依赖于：`docs/reports/2026-05-16-capability-radar-assessment.md`、`tests/unit/test_public_docs_quality.py`、产品叙事/汇报材料
- 对外接口：仓库根级产品架构入口、runtime truth seams、产品级 subsystem framing

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate PRODUCT_ARCHITECTURE.md
python3 -m pytest tests/unit/test_product_architecture_docs_quality.py tests/unit/test_public_docs_quality.py tests/unit/test_backlog_doc_truth_refresh.py -q --override-ini="addopts=" --tb=no
```

## 📚 文档位置

- 产品总览：`README.md`
- 产品架构：`PRODUCT_ARCHITECTURE.md`
- 能力全景：`FEATURES_OVERVIEW.md`
- 能力地图：`docs/01-users/02-core-concepts/product-capability-map.md`
- 架构专题入口：`docs/20-architecture/README.md`

## 🔄 如何更新本文件

- 当 runtime truth seams、核心子系统分层或产品默认路径变化时，先更新对应真值内容，再同步本页叙事。
- 新增相关产品入口时，只补充路由表与相关文档，不重写无关章节。
- 修改后运行本页中的结构校验与聚焦文档测试。
