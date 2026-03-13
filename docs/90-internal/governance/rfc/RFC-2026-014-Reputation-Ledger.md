---
RFC-ID: RFC-2026-014
Title: Epoch Epsilon: Decentralized Reputation & Staking Ledger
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



# RFC-014: 分布式声誉与权益账本

## 1. 背景
随着 B-OS 进化为蜂巢心智 (Hive Mind)，任务在节点间频繁转手。为了确保“接力棒”传给可靠的节点，必须建立一套基于历史表现的评价体系。

## 2. 详细设计

### 2.1 声誉模型
每个节点在联邦网络中拥有一个声誉分 (Reputation Score)，范围 [0.0, 1.0]。
计算指标：
- **Success Rate (成功率)**: 完成任务数 / 接收任务总数。
- **Quality Score (质量分)**: 任务产出的平均审计分数。
- **Latency Bonus (响应加成)**: 平均响应时间相对于系统基准的倍率。

### 2.2 ReputationLedger
存储结构 (SQLite):
- `node_id`: 节点唯一标识。
- `tasks_completed`: 累计完成总数。
- `total_quality`: 累计质量分。
- `reputation`: 当前计算出的声誉值。
- `last_updated`: 最后一次评分时间。

### 2.3 反馈机制 (Feedback)
当 Symphony 任务在一个节点完成并经过审计后，原发起节点（或审计节点）向联邦网络发送评价消息：
`bos://economy/reputation/report --payload {"node_id": "...", "quality": 0.9, "success": true}`

### 2.4 权益质押 (Staking)
接收高价值（High-EU）任务的节点必须质押一部分本地 EU。若任务失败，质押金将被扣除并转入系统公共池（Nectar Reservoir）。

## 3. 验证场景
- 模拟节点 A 连续成功完成任务，其声誉分稳步上升。
- 模拟节点 B 任务频繁失败，其声誉分触发熔断阈值，不再接收新任务。

## 4. 安全考虑
- **Sybil 攻击**：通过大量注册新节点刷分。防御：新节点初始声誉极低，且必须通过完成低价值任务逐步积累。
- **评价伪造**：只有任务的发起者或持有 Prime Token 的审计者才能发送评价。
