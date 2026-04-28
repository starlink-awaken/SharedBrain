---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 跨机突触联动 (Cross-Node Synapse Link)

## Phase 1: 分布式发现与握手 (P2P Discovery & Handshake)
- [x] Task: 在 `D_Gateway` 中实现基于 UDP 广播或 mDNS 的节点发现机制。
- [x] Task: 定义并实现 `Soul Handshake` 协议，节点间交换鉴权信息与基础状态。
- [x] Task: 在 `Z-Microkernel` 的路由层实现分布式节点表 (Node Registry) 的动态注册与注销。
- [x] Task: Conductor - User Manual Verification '[checkpoint: Phase 1: 分布式发现与握手' (Protocol in workflow.md)

## Phase 2: 跨节点任务路由 (Cross-Node Routing)
- [x] Task: 升级 `CapabilityMatcher` 和 `CapabilityRegistry`，使其能够查询远程节点广播的 Worker 能力。
- [x] Task: 扩展 `ArterialOrchestrator`，当分配到远程 Worker 时，通过 HTTP/RPC 将任务 Payload 转发到远程 `D_Gateway`。
- [x] Task: 远程节点接纳任务后，实现在其本地的 `tool_dispatcher` 执行并将状态回传给主节点。
- [x] Task: Conductor - User Manual Verification '[checkpoint: Phase 2: 跨节点任务路由' (Protocol in workflow.md)

## Phase 3: 事实图谱联合与安全防线 (FactGraph Federation & Security)
- [x] Task: 实现基于 Cluster Key 的对称加密鉴权，拒绝非授权节点接入。
- [x] Task: 提供跨界图谱查询接口，使得主节点的 `Symphony Master` 可以拉取远程节点生成的中间产物 (Artifacts)。
- [x] Task: 编写多实例本地模拟测试，验证完整的跨机派发和图谱沉淀闭环。
- [x] Task: Conductor - User Manual Verification '[checkpoint: Phase 3: 事实图谱联合与安全防线' (Protocol in workflow.md)

