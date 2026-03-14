---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Core architecture document for the Universal Synapse model in SharedBrain B-OS.
Tags:
- architecture
- synapse
- orchestration
- protocols
---

## 0. 形式化摘要 ≝

```logic
Document(UniversalSynapseArchitecture) :
    Define(Goal)    : 说明“万物皆突触”模型如何统一系统内外部能力编排
    Define(Scope)   : 黑盒状态机、统一突触抽象、调度与交互模型
□ (Universal_Synapse_Clear ↔ Readers_can_trace_how_diverse_capabilities_share_a_common_interface)
Constraint: "[!!] Universal synapse docs must distinguish architecture model from concrete transport adapters"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务需要解释统一能力抽象、调度哲学或跨边界交互时，优先使用本页。
>
> **使用时机**:
> 1. 说明内外部能力为何被统一建模时
> 2. 分析调度器面对不同执行体的抽象方式时
>
> **禁止行为**:
> - 不要把抽象层定义误写成某个 transport 的实现细节

# SharedBrain B-OS: Universal Synapse Architecture (USA)

## 1. 核心哲学 (Core Philosophy)
在 B-OS 中，"万物皆突触" (Everything is a Synapse)。无论是内部的大模型、外部的 CLI 工具、GitHub 的 Webhook，还是真实的人类，在系统的调度器 (Orchestrator) 看来，它们都是平等的**黑盒状态机**。

本架构旨在实现：
- **一致性 (Consistency)**: 统一的通信协议和生命周期。
- **强扩展性 (Extensibility)**: 新增任何类型的 Worker 都不需要修改核心调度逻辑。
- **进化能力 (Evolvability)**: 突触可以根据代谢 (EU) 和表现被自然淘汰或升级。

---

## 2. 统一接口契约 (The Universal Contract)

### 2.1 Message Envelope (信封协议)
所有跨突触的通信必须封装在标准的 `MessageEnvelope` 中，通过 `messages.db` 传递。

```python
class MessageEnvelope:
    id: str                 # 唯一消息 ID
    source: str             # 发送方 ID (e.g., "orchestrator", "github_sensor")
    target: str             # 接收方 ID (e.g., "claude_cli_01", "broadcast")
    type: str               # 消息类型: COMMAND, EVENT, RECEIPT, RESULT, ERROR
    payload: dict           # 实际内容 (Schema 随 type 变化)
    context_hash: str       # 关联的上下文快照 Hash (防幻觉)
    eu_budget: float        # 该任务分配的能量预算
    ttl: int                # 消息存活时间 (时间戳)
```

### 2.2 ISynapseWorker (突触基类)
所有突触必须实现该接口，或通过 Adapter 包装成该接口。

```python
class ISynapseWorker(ABC):
    @abstractmethod
    def describe(self) -> AgentCard:
        """返回能力名片：包含 capabilities, cost_class, mode (active/passive)"""
        pass

    @abstractmethod
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """接收任务，返回回执。如果拒绝（如 EU 不足或能力不匹配），抛出异常。"""
        pass

    @abstractmethod
    def heartbeat(self) -> dict:
        """返回当前状态：负载、健康度、剩余 EU"""
        pass
```

## 3. 适配器层架构 (The Adapter Layer)
为了让异构的执行体符合 `ISynapseWorker` 接口，我们引入 Adapter 模式。

### 3.1 LLM Adapter (内建轻量突触)
- **定位**: 处理高频、逻辑确定的任务（如代码审查、结构化数据提取）。
- **机制**: 直接继承 `AgentDaemonBase`。收到 `COMMAND` 消息后，组装 Prompt，调用内部 `llm_adapter.py`，将结果封装为 `RESULT` 消息写回总线。
- **优点**: 零进程开销，极低延迟。

### 3.2 CLI Adapter (外挂重型突触)
- **定位**: 处理需要复杂工具链和沙箱环境的任务（如 `claude-code` 自动重构）。
- **机制**:
  1. **Spawn**: 收到任务后，`subprocess.Popen` 拉起 CLI。
  2. **Inject**: 通过 `--context-file` 注入任务上下文，通过环境变量注入 `MCP_SERVER_URL`。
  3. **Bridge**: CLI 启动后，通过 MCP 协议连接到系统的 `messages.db`，读取具体指令。
  4. **Reap**: 当 CLI 通过 MCP 发送 `RESULT` 或 `EU` 耗尽时，Adapter 发送 `SIGTERM` 回收进程。

### 3.3 Sensor Adapter (感知型突触)
- **定位**: 系统的“感官”，将外部事件转化为内部驱动力。
- **机制**: 监听外部源（如 Webhook 端口、Kafka 队列、Log 文件）。当特定模式匹配时，生成一条 `EVENT` 类型的消息扔进总线。
- **联动**: Orchestrator 订阅特定类型的 `EVENT`，从而触发新的 Symphony 流程。

### 3.4 HITL Adapter (交互型突触)
- **定位**: 需要人类决策的网关（如高权限操作审批）。
- **机制**: 收到任务后，调用 Slack/Discord API 发送交互式卡片。Adapter 挂起并暴露一个 Webhook 供人类点击。收到人类反馈后，转化为 `RESULT` 写回总线。
## 4. 黑盒调度逻辑 (The Orchestrator's View)
在 Orchestrator 看来，所有 Worker 都是黑盒。它只关心能力匹配和状态流转。

### 4.1 状态机 (Task State Machine)
- `PENDING`: 任务已创建，等待分配。
- `DISPATCHED`: 已写入目标 Worker 的 Inbox，等待 `RECEIPT`。
- `IN_PROGRESS`: 收到 `RECEIPT`，Worker 正在处理。
- `COMPLETED`: 收到 `RESULT` 消息，结果校验通过。
- `FAILED`: 收到 `ERROR` 消息，或超时未收到心跳。

### 4.2 路由策略 (Routing Strategy)
Orchestrator 根据任务的 `requirements` 进行智能路由：
1. **硬约束匹配**: 如果任务明确要求 `requires_mcp: true`，则只会在 `CLI Adapter` 注册的 Worker 中寻找。
2. **成本优先**: 如果任务是简单的文本处理，优先路由给 `cost_class: low` 的 `LLM Adapter`。
3. **负载均衡**: 在满足前两者的前提下，选择 `current_load` 最低的 Worker。
## 5. 代谢闭环与生命周期 (Metabolism & Lifecycle)
系统的稳定性依赖于严格的能量 (EU) 控制。

### 5.1 EU 预算分配
Orchestrator 在发送 `COMMAND` 时，必须在 `Envelope` 中附带 `eu_budget`。
- **CLI Adapter**: 将 `eu_budget` 映射为子进程的 CPU/内存限制 (cgroups) 或强制的最大运行时间 (Timeout)。
- **LLM Adapter**: 将 `eu_budget` 映射为最大 Token 消耗量。

### 5.2 异常处理 (Immunity Response)
如果 Worker 耗尽了 EU 仍未返回 `RESULT`：
1. Adapter 强制终止底层执行体 (Kill Popen / Cancel API Request)。
2. Adapter 向总线发送 `ERROR (EU_EXHAUSTED)` 消息。
3. Orchestrator 收到错误，将任务标记为 `FAILED`，并可能触发重试或降级策略。

## 6. 总结 (Conclusion)
通过 `ISynapseWorker` 和 `Adapter` 模式，我们将 B-OS 从一个“只能调用脚本的系统”升级为一个**“可以与任何外部系统（人类、API、CLI、传感器）无缝协作的数字生命体”**。这种架构具备极强的扩展性，为未来的演化奠定了坚实的基础。
