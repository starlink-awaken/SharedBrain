---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Epoch Delta Core: 分布式自主核心

## Phase 1: 多进程沙盒与 AsyncIPC 基础设施 (P0) [checkpoint: 5c2b2e2]
- [x] **Task: 编写多进程隔离失败测试** 81911ec
    - [x] 创建 `tests/unit/nucleus/test_process_isolation.py`
- [x] **Task: 实现 AsyncIPCGateway (Unix Sockets)** 5620311
    - [x] 在 `nucleus/Z-Microkernel/infrastructure/ipc/` 下构建异步 Socket 服务端
- [x] **Task: 实现 WorkerProcessPool 与 Supervisor** dde2405
    - [x] 封装 `subprocess.Popen` 管理 Agent 生命周期
- [x] **Task: Conductor - User Manual Verification 'Phase 1: 多进程编排' (Protocol in workflow.md)** 5c2b2e2

## Phase 2: Hybrid-DHT P2P 发现机制 (P1)
- [x] **Task: 实现 Kademlia 核心路由表**
- [x] **Task: 实现 Gossip 状态广播协议**
- [x] **Task: P2P 物理通信层 (UDP/Crypto)**
- [x] **Task: Conductor - User Manual Verification 'Phase 2: P2P 联邦' (Protocol in workflow.md)**

## Phase 3: AMM 动态定价与负载感知 (P1)
- [x] **Task: 实现负载感应器（Load Sensors）**
- [x] **Task: 实现 AMM 定价计算逻辑**
- [x] **Task: Conductor - User Manual Verification 'Phase 3: 动态定价' (Protocol in workflow.md)**

## Phase 4: 全量集成与平滑更新 (P2)
 - [x] **Task: 实现 LegacyBridge 适配器**
 - [x] **Task: 编写全链路端到端集成测试**
 - [x] **Task: 更新全局 AGENTS.md 导航体系**
 - [x] **Task: Conductor - User Manual Verification 'Phase 4: 全量验证' (Protocol in workflow.md)**
