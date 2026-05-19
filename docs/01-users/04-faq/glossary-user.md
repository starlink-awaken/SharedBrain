---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# B-OS 术语表

> B-OS 核心概念、术语和缩略语定义

## A

### Agent (智能体)
: 能够自主执行任务的 AI 实例，具有身份(Capability)、记忆(Memory)和目标(Goal)。

### API (应用程序接口)
: B-OS Daemon 提供的 REST/RPC 接口，供 CLI 和外部系统调用。

## B

### Base Membrane (基膜)
: 隔离内外域的边界，确保 B-OS 内部的封装性和外部交互的规范性。

### B-OS (Brain Operating System)
: SharedBrain 的核心操作系统，一个基于 AI Agent 的分布式智能协作平台。

### Bootstrap Node (引导节点)
: 联邦网络中首个启动的节点，用于帮助其他节点发现和加入网络。

## C

### Capability (能力标签)
: Worker 注册时声明的能力标识，如 `code`、`analysis`、`research`、`memory`。

### CLI (命令行界面)
: `bos` 命令行工具，用户与 B-OS 交互的主要入口。

### Conductor (导体)
: 管理循环(Cycle)和阶段(Phase)执行的协调器。

## D

### Daemon (守护进程)
: B-OS 的核心运行时进程，管理任务队列、Worker 池和 EU 结算。

### Domain (域)
: B-OS 的功能模块，以 `D-*` 前缀标识，如 `D_Execution`、`D_Memory`。

## E

### EU (Energy Unit / 能量单位)
: B-OS 的经济货币，用于任务调度预算控制和跨组件结算。

### Entity (实体)
: FactGraph 中的节点，代表知识图谱中的一个概念或对象。

## F

### FactGraph (事实图谱)
: 基于实体-关系-实体三元组的知识表示系统。

### Federation (联邦网络)
: B-OS 的 P2P 网络，支持跨节点任务协作和知识共享。

## G

### Genesis (创世系统)
: B-OS 的 Agent 原型创建系统，通过 Archetype、Ego 和 Spore 定义 Agent 灵魂。

## H

### Harness (能力等级)
: B-OS Agent 的成熟度评估框架，从 Level 0 (Reactive) 到 Level 5 (Autonomous)。

### HoloMemory (全息记忆)
: B-OS 的三层记忆系统：FactGraph、HoloStorage、SynapseRef。

### HoloStorage (全息存储)
: 多视角知识快照，支持时序变化追踪。

## I

### Intent (意图)
: 用户提交任务时对目标任务的自然语言描述。

## M

### MCP (Model Context Protocol)
: 大语言模型的上下文协议，支持 Tool 调用和资源访问。

### Memory (记忆)
: B-OS 中持久化存储的知识和经验。

## N

### NKS (Nucleus Kernel Service)
: 核心内核服务，提供 Agent 生命周期管理。

### NL (Natural Language)
: 自然语言，用于 `bos ask` 命令的自然语言接口。

## O

### Organ (器官)
: B-OS 的功能模块，在 `organs/D_*/` 目录下实现特定领域功能。

## P

### Possession (角色占有)
: 通过加载 Soul 文件激活特定 AI 角色的机制。

### P2P (点对点)
: 去中心化的节点通信模式，不依赖中央服务器。

### Priority (优先级)
: 任务优先级 1-10，越高越优先被 Worker 拾取。

## R

### Radar (雷达)
: Swarm 的 Worker 状态监控界面，显示 EU 消耗和任务状态。

### ResultBus (结果总线)
: 存储任务执行结果的组件，支持 `bos results list/show` 查询。

## S

### Session (会话)
: Possession 建立的工作上下文，包含 Role、Capabilities 和 TTL。

### Soul (灵魂)
: Agent 的身份定义文件（YAML），包含 identity、capabilities、constraints。

### Swarm (蜂群)
: B-OS 的分布式 Worker 池，支持并行任务处理。

### SynapseRef (突触索引)
: 跨域关联指针，支持快速联想检索。

## T

### Task (任务)
: B-OS 的工作单元，通过 `bos task submit` 提交。

### TaskStore (任务存储)
: 持久化任务队列，支持 FIFO/Priority 调度。

### Tenant (租户)
: EU 经济系统中的独立账户单元，有配额上限。

### TTL (Time To Live)
: 会话或角色的有效期。

## W

### Worker (工作者)
: 执行任务的 Agent 实例，属于 Swarm 池中的计算节点。

### Workflow (工作流)
: 任务执行的思考路径编排策略。

## B

### BOS-URI (B-OS 统一资源标识符)
B-OS 内部的资源寻址方案，格式为 `bos://<Organ>/<Path>/<Action>`。

| URI 示例 | 说明 |
|----------|------|
| `bos://economy/ledger/balance` | 查询 EU 余额 |
| `bos://execution/swarm/radar` | 获取 Worker 状态 |
| `bos://memory/fact_graph/query` | 查询事实图谱 |
| `bos://execution/intent/digest` | 提交任务 |

---

*最后更新：2026-03-21*
