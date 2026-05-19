---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: P2P Anti-Storm & Congestion Control (TRK-021-STORM)

## Overview
SharedBrain 联邦网络中的 `SYNC_FACTS` 和 `broadcast` 机制在节点规模扩大时面临广播风暴风险。本 Track 旨在 `D_Gateway` 层引入工业级的拥塞控制机制，确保联邦通信的健壮性。

## Functional Requirements
### 1. 全局令牌桶限流 (Token Bucket Rate Limiting)
- 为 `bos://gateway/p2p/*` 相关的路由实装 QPS 限制。
- 支持针对特定 Node ID 的配额管理。

### 2. 三态熔断器 (Circuit Breaker Enhancement)
- 加固 `federation_router.py` 中的熔断器逻辑（CLOSED, OPEN, HALF-OPEN）。
- 当目标节点连续超时或报错时，自动切断链路并进入冷却期。

### 3. 指数退避重试 (Exponential Backoff)
- 实现统一的 RPC 重试装饰器，避免在网络波动时产生突发重试洪峰。

## Acceptance Criteria
- [ ] 模拟并发 1000+ 次 `query_facts` 请求，系统能通过限流器拦截并返回 429。
- [ ] 模拟目标节点崩溃，熔断器能在 3 次连续失败后正确进入 OPEN 状态。
- [ ] 熔断器在冷却期后能自动尝试进入 HALF-OPEN 进行链路探测。
- [ ] 全量 P2P 集成测试通过。
