---
Type: Architecture Whitepaper
Status: ACTIVE
Version: 1.0.0
Owner: '@PrincipalArchitect'
Layer: Z-Core
Summary: "SharedBrain B-OS Universal Synapse Architecture Evolution Whitepaper"
Authority: docs/AGENTS.md
---

# SharedBrain B-OS: Universal Synapse Architecture Evolution Whitepaper

## 1. 摘要 (Executive Summary)

本白皮书记录了 SharedBrain B-OS 中 **Universal Synapse Architecture (通用突触架构)** 的演进历程。从最初的单体、硬编码的 Mock Worker 模式，演进为支持高并发、多模态、事件驱动且具备生物隐喻（免疫与代谢）的分布式微内核架构。

本次演进彻底打通了 PAI 算法模式与 Prime 架构的壁垒，实现了内部 LLM 调用、外部 CLI 包装、人类在环（HITL）以及传感器（Sensor）的统一抽象与调度。

## 2. 演进背景 (Background)

在 B-OS 早期版本中，Worker 的协作模式存在以下局限性：
1. **类型单一**：主要依赖 `CliAvatarWorker` 通过子进程调用外部工具，缺乏对内部 LLM 直接调用的原生支持。
2. **通信耦合**：消息传递依赖于松散的字典结构，缺乏统一的契约（Contract），导致路由和解析容易出错。
3. **并发瓶颈**：底层的 SQLite 消息总线在多 Worker 并发写入时，容易触发 `database is locked` 的 I/O 错误。
4. **缺乏生命周期管理**：消息没有 TTL（生存时间），系统缺乏对失控 Worker 的熔断和隔离机制。

## 3. 核心架构设计 (Core Architectural Design)

为了解决上述问题，我们引入了 **Universal Synapse Architecture**，其核心包含以下几个支柱：

### 3.1 统一接口契约 (ISynapseWorker & MessageEnvelope)
所有突触节点必须实现 `ISynapseWorker` 接口，并使用 `MessageEnvelope` 进行通信。
- `MessageEnvelope`：标准化的消息信封，包含 `id`, `source`, `target`, `type` (COMMAND/EVENT/RESULT), `payload`, `eu_budget`, `ttl`。
- `ISynapseWorker`：定义了 `describe()` (自我描述), `accept()` (接收任务并扣除 EU), `heartbeat()` (健康检查) 等核心方法。

### 3.2 多模态突触矩阵 (Multi-Modal Synapse Matrix)
架构支持四种核心突触类型，覆盖所有业务场景：
1. **InternalLlmWorker (Track 2)**：内部 LLM 突触，直接调用模型 API，低延迟，低成本。
2. **CliAvatarWorker (Track 1)**：外部 CLI 突触，包装现有命令行工具，高扩展性。
3. **HitlWorker (Human-In-The-Loop)**：人类在环突触，挂起任务等待人类审批或输入，用于高风险操作。
4. **SensorWorker (Event-Driven)**：传感器突触，被动监听外部事件（如文件变化、Webhook），主动向总线发射 `EVENT` 信封。

### 3.3 生物隐喻的深度落地 (Biological Metaphors)
- **代谢系统 (Metabolism)**：引入 EU (Energy Unit) 预算机制。每个 Worker 有初始 EU，接收任务需扣除对应的 `eu_budget`。EU 耗尽则拒绝任务，模拟生物的能量消耗。
- **免疫系统 (Immunity)**：`SynapseRegistry` 提供 `quarantine_synapse` 接口，允许免疫器官将异常 Worker 隔离下线。
- **排泄系统 (Excretion)**：新增 `MessageJanitor` 守护进程，定期清理超时（TTL）消息和死信，防止总线拥堵。

## 4. 深度优化与健壮性 (Deep Optimizations)

在多角色（CTO、架构师、安全负责人）审议后，我们实施了以下关键优化：
1. **高并发总线**：强制开启 SQLite `WAL` (Write-Ahead Logging) 模式，解决并发写入锁竞争。
2. **防洪限流**：在总线入口实现基于内存的 Rate Limiting（100 msgs/min/source），防止恶意或死循环 Worker 冲垮系统。
3. **沙盒加固**：严格校验 `BOS_ROOT` 绝对路径，防止路径穿越攻击。

## 5. 业务场景覆盖 (Business Scenario Coverage)

基于此架构，我们可以快速扩展各种业务级 Worker：
- **代码审查**：通过 `InternalLlmWorker` 订阅 GitHub PR 事件。
- **自动化部署**：通过 `SensorWorker` 监听合并事件，触发 `HitlWorker` 等待人类审批，最后由 `CliAvatarWorker` 执行部署脚本。
- **信息搜集**：开发特定的 Web Scraper Worker，定时抓取数据并投入总线。

## 6. 结论 (Conclusion)

Universal Synapse Architecture 的全面实装，标志着 SharedBrain B-OS 从一个简单的任务执行器，正式蜕变为一个具备自我调节、高可扩展、多模态协同的数字生命体操作系统。它为未来的跨节点分布式部署和更复杂的 Swarm 智能奠定了坚实的基础。
