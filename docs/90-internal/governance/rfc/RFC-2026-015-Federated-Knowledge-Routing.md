---
RFC-ID: RFC-2026-015
Title: Epoch Epsilon: Federated Knowledge Routing & Query Forwarding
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



# RFC-015: 联邦知识路由与查询转发协议

## 1. 背景
单个节点的 `FactGraph` 只包含该节点的局部观测和执行记录。为了实现全局认知，当本地查询结果不足时，必须允许查询请求在联邦网络中安全地转发和聚合。

## 2. 详细设计

### 2.1 联邦查询流 (Query Flow)
1.  **本地阶段**: `FactGraph.query()` 首先在本地 SQLite 执行。
2.  **触发阈值**: 如果本地返回结果数为 0（或低于特定阈值 `FEDERATED_MIN_THRESHOLD`），且查询参数包含联邦标志。
3.  **发现阶段**: 通过 `Discovery.lookup("bos://memory/fact/query")` 获取联邦中所有在线的知识节点。
4.  **分发阶段**: 利用 `FederationRouter` 向这些节点并行发送 `POST /api/v1/memory/fact/query`。
5.  **聚合阶段**: 本地节点收集所有远程返回的 `triples`，根据 `timestamp` 进行去重（LWW），并按 `importance` 排序。

### 2.2 循环保护与隐私
-   **TTL (Time-To-Live)**: 每个联邦查询携带一个 `hop_count`，默认为 1（仅限一级邻居），防止查询风暴和无限循环。
-   **隐私屏蔽**: 节点在响应远程查询时，会自动过滤标记为 `visibility: local` 的事实。

### 2.3 接口定义
`bos://memory/fact/query`
-   `params`: `{"sub": "...", "pred": "...", "obj": "...", "federated": true, "hop_count": 1}`

## 3. 验证场景
-   节点 A 拥有事实 `(User, knows, Alice)`。
-   节点 B 拥有事实 `(Alice, is, Architect)`。
-   在节点 A 执行联邦查询 `(?, is, Architect)`，应能成功通过节点 B 获取到 Alice。

## 4. 演进
-   **布隆过滤器 (Bloom Filter)**: 节点可以定期广播其拥有事实的布隆过滤器快照，进一步优化路由效率，减少无效请求。
