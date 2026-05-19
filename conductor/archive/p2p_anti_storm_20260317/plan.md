---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: P2P Anti-Storm & Congestion Control (TRK-021-STORM)

## Phase 1: 限流器与熔断器核心实装 (Core Control Logic)
- [x] Task: 在 `D_Gateway` 中实装基于 `asyncio` 的令牌桶限流器。
- [x] Task: 重构 `FederationRouter` 的熔断机制，确保状态机流转严谨。
- [x] Sub-task: 编写单元测试验证限流与熔断的边界条件。

## Phase 2: RPC 调用栈集成 (Integration)
- [x] Task: 将限流器与熔断器挂载到 `bos://gateway/p2p/call` 路由。
- [x] Task: 实现 `ExponentialBackoff` 装饰器并应用到 `DHTNode` 调用点。

## Phase 3: 压力测试与内稳态对齐
- [x] Task: 编写“风暴模拟器”集成测试，验证在高负载下的系统吞吐保护。
- [x] Sub-task: 将网络拥塞指标暴露给 `MetabolicMonitor` 触发内稳态警报。

## Phase 4: 核验与交付
- [x] Task: 运行 8600+ 全量测试回归。
- [x] Task: Conductor - User Manual Verification 'Phase 4: Anti-Storm' (Protocol in workflow.md)
