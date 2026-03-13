---
RFC-ID: RFC-2026-008
Title: Epoch Delta: Distributed Consensus & CRDT Memory Sync
Status: PROPOSED
Author: '@Prime'
Created: '2026-03-13'
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# RFC-008: 分布式共识与 CRDT 记忆同步

## 1. 背景
随着 B-OS 进化为多节点联邦网络 (RFC-006)，各个节点的 `D-Memory` 可能会产生知识分歧。系统需要一种最终一致性 (Eventual Consistency) 机制来同步全局事实。

## 2. 详细设计

### 2.1 状态去重与权威代理
废弃网关层独立的 JSON 缓存。`MemorySyncManager` 降级为单纯的 **同步协议代理**，它不直接持有数据，所有读写均委托给 `D-Memory/UnifiedMemoryAPI`。

### 2.2 LWW 合并策略
使用最后写入者胜出 (Last-Write-Wins, LWW) 机制。
- 数据结构扩展：`MemoryItem` 必须携带 `timestamp` (写入时间) 和 `node_id` (来源节点)。
- **规则 1**: `T_remote > T_local` -> 覆盖本地。
- **规则 2**: `T_remote == T_local` 且内容不同 -> 触发 RFC-003 的 `ConflictResolver`。

### 2.3 Gossip (Anti-Entropy) 协议
在 `D-Gateway` 中引入周期性的 Gossip 任务：
1. **Push**: 将本地最近 10 分钟更新的条目推送给随机的 3 个 DHT 邻居。
2. **Pull**: 向邻居请求其时间戳大于本地 `last_sync` 的条目。

### 2.4 API 扩展
在 `APIGateway` 新增：
- `POST /api/v1/sync/push`: 接收远程条目并执行 `merge`。

## 3. 安全与隔离
- 同步操作必须携带合法的 `BOS_CLUSTER_KEY`。
- 同步产生的跨膜调用 (`bos://memory/write`) 必须受 `RFC-004` 免疫隔离机制保护。
