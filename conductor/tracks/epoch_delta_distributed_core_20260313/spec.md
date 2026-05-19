---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Epoch Delta Core: 分布式自主核心 (IPC, Hybrid-DHT & AMM)

## Overview
本音轨标志着 B-OS 从单节点编排向 **True Distributed Autonomy**（真实分布式自主）的跨越。目标是实现物理级别的 Agent 隔离（多进程）、去中心化的节点发现机制，以及基于系统负载的经济自动做市机制。

## Functional Requirements
1.  **多进程沙盒与 AsyncIPC (P0)**:
    *   实现 `WorkerProcessPool`：每个 Agent 实例运行在独立的 `subprocess` 中。
    *   构建 `AsyncIPCGateway`：通过 Unix Domain Sockets 实现微内核与 Worker 之间的高性能异步通信。
    *   实现 `ProcessSupervisor`：监控 Worker 进程状态，支持自动重启。
2.  **Hybrid-P2P 发现机制 (P1)**:
    *   **Kademlia 路由**：基于 XOR 距离的结构化节点寻址。
    *   **Gossip 广播**：全网状态同步（心跳、负载信息、Nectar 指数）。
3.  **负载驱动型 AMM 定价引擎 (P1)**:
    *   实现 `PricingOracle`：实时聚合本节点 CPU、内存和 IO 负载。
    *   动态调价逻辑：根据资源紧张程度自动调整 Nectar 消耗率。
4.  **平滑更新兼容层 (P2)**:
    *   实现 `LegacyBridge`：兼容旧版的单进程 Worker 调度。

## Non-Functional Requirements
-   **隔离性**：Worker 进程崩溃不得影响微内核稳定性。
-   **延迟**：IPC 通信 < 50ms，DHT 查询 < 200ms。

## Acceptance Criteria
- [ ] **AC1**: Worker 进程被 kill 后自动拉起。
- [ ] **AC2**: 通过 Unix Socket 成功跨进程下发任务。
- [ ] **AC3**: 节点间通过 Kademlia 成功发现远程 Organs。
- [ ] **AC4**: 资源负载增加时 Nectar 单价动态上浮。
- [ ] **AC5**: 全量集成测试全绿。

## Out of Scope
- 公网 NAT 穿透。
- eBPF 内核级别硬隔离。
