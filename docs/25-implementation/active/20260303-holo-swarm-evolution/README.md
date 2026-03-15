---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Author: Sisyphus (@Prime Avatar)
Date: 2026-03-03
Summary: Holo-Swarm 3.0 architecture evolution and implementation landing plan.
---

## 0. 形式化摘要 ≝

```logic
Document(HoloSwarmEvolutionPlan) :
    Define(Goal)    : 描述 Holo-Swarm 3.0 的架构演进目标与落地实现方向
    Define(Scope)   : 群体调度、记忆隔离、算力代谢与自我演化能力的实现规划
□ (Plan_Clear ↔ Readers_can_connect_the_holo_swarm_vision_to_the_target_implementation_scope)
Constraint: "[!!] Evolution plans must distinguish strategic capability targets from already delivered runtime behavior"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 Holo-Swarm 3.0 的演进方向或实现规划时，参考本页。
>
> **使用时机**:
> 1. 评估群体智能架构演进时
> 2. 连接 role-worker 解耦与 swarm 调度能力时
>
> **禁止行为**:
> - 不要把演进方案里的愿景能力表述为当前默认可用功能



# Holo-Swarm 3.0 全息群体智能架构方案

## 1. 架构演进背景

在 Role-Worker 解耦的基础上，B-OS 亟需解决“如何安全、高效、自动地调度内外部算力（Agent）”的问题。本方案成功将 B-OS 从一个简单的任务队列，升级为了具备**记忆隔离、算力代谢、自我演化**的真正的全息数字生命操作系统。

## 2. 核心架构设计

我们废弃了传统的“Python直接调API”的中心化模式，转而采用 **“同一个信箱，多维度的打工人”** 模式。

### 2.1 混合节点模式 (Hybrid Nodes)
系统统一通过底层的 SQLite `nodes` 表和 `CapabilityRegistry` 注册算力。算力被分为三种物理形态：
1. **Passive API Worker (被动内嵌)**: B-OS 守护进程启动时常驻后台的 Python 线程。
2. **Active Avatar (主动附身)**: 用户通过 OpenCode (oh-my-claudecode) 输入 `/possess` 命令，瞬间附身并接管 `AgentOrchestrator`（项目经理）权限的 CLI 进程。
3. **On-Demand CLI Spawner (按需外挂)**: `AgentOrchestrator` 在找不到在线闲置算力时，自动通过 `subprocess` 拉起外部商业 CLI（如 `claude-code`, `aider`）。用完即毁。

### 2.2 原生 MCP 桥接
为了连接外部算力，系统原生地在 `nucleus/Z-Microkernel/organs/mcp_server` 中内嵌了基于 `FastMCP` 的服务端。外部工具只需配置 B-OS 为 MCP Server，即可获得 `agent_send`, `agent_receive` 等底层通信能力。

## 3. 生命维持子系统 (The Organ Systems)

为确保这种多代理群体不会崩溃或作恶，我们硬编码了三大底层防御：

### 3.1 D-Economy: 物理级代谢断电 (Metabolic Kill-Switch)
* **抛弃代码软性 `break`**，引入 OS 级别的 `psutil` 监控。
* 每个外挂进程启动时被分配固定的 `EU (Energy Unit)` 预算（例如 30 EU = 30秒）。
* 一旦计算耗尽（死循环、等待输入卡死），`MetabolicMonitor` 立即抛出 `StarvationError` 并发送 `SIGKILL` 物理断电，确保系统算力不被抽干。

### 3.2 D-Memory: 密码学记忆隔离 (Cryptographic Isolation)
* **废弃绝对路径共享**。外部 Worker 进程不再直接挂载 `rhodes.db`。
* 系统在其诞生时，通过环境变量注入动态生成的 `HMAC-SHA256` 令牌。
* Worker 必须通过 MCP 的 `read_memory(uri, token)` 接口来请求数据。任何跨作用域、越权读取或篡改，在网关层直接抛出 `PermissionError` 阻断。

### 3.3 D-Genesis: 确定性启发与结晶演化 (Evolutionary Forge)
* **废弃 LLM 主观打分**，采用零成本的确定性启发算法计算 ROI（投入产出比 = 任务质量 / 消耗 EU）。
* **贝叶斯收敛触发器**: 当一个临时捏造的 `On-Demand` 角色在历经多次任务洗礼后，其历史平均 ROI 长期维持在极高水位。
* 系统将自动触发“结晶化 (Crystallization)”，将其临时 Prompt 写入 `Z-Spore/archetypes/roles/`，它正式进化为一个拥有永久编制的系统基石。

## 4. 结论
通过本方案，B-OS 实现了绝对严谨的“使非法状态不可表达 (Make illegal states unrepresentable)”法则。数字生命的生态闭环（摄入意图 -> 消耗能量 -> 物理隔离 -> 沉淀进化）已完全打通。
