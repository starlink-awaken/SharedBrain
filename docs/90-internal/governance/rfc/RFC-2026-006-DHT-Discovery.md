---
RFC-ID: RFC-2026-006
Title: Epoch Delta: Global DHT-based Node Discovery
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



# RFC-006: 全球 DHT 节点发现协议

## 1. 背景
B-OS 目前的局域网广播模式 (UDP Broadcast) 限制了系统的地理分布能力。为了实现 Epoch Delta 的联邦愿景，必须迁移到基于 DHT 的全球寻址模型。

## 2. 详细设计

### 2.1 节点标识 (NodeID)
每个 B-OS 节点必须拥有唯一的 160 位标识符。
- **算法**：`SHA1(node_identity.json + machine_id)`。
- **格式**：40 位十六进制字符串。

### 2.2 寻址空间 (XOR Metric)
使用 Kademlia XOR 距离算法计算节点间的逻辑接近度。

### 2.3 消息协议 (RPC)
在 `D-Gateway` 中引入以下点对点消息：
- `PING`: 探测节点存活。
- `PONG`: 响应探测。
- `FIND_NODE`: 请求距离 target 最近的 K 个节点。
- `NEIGHBORS`: 返回结果列表。

### 2.4 引导逻辑 (Bootstrap)
1. **本地发现**：保留 UDP 广播作为冷启动时的“本地加速器”。
2. **种子引导**：通过配置文件或环境变量加载硬编码的种子节点列表。
3. **递归查询**：从种子节点开始，通过 `FIND_NODE` 逐步填满本地的 K-Buckets。

## 3. 验证场景
- 模拟节点 A 在局域网 1，节点 B 在局域网 2（通过公网 IP 连通）。
- 节点 A 通过种子节点发现节点 B，并在 `dht_routing_table` 中成功记录。

## 4. 安全考虑
- 消息必须包含时间戳和 HMAC 签名，防止重放攻击和冒充（Phase 4 深度免疫加固点）。
