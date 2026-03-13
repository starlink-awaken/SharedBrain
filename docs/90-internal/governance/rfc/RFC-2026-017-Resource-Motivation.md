---
RFC-ID: RFC-2026-017
Title: Epoch Zeta: Resource-Driven Motivation & Homeostasis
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



# RFC-017: 资源驱动的动机模型与稳态系统

## 1. 背景
在实现了基础的 `EgoEngine` 后，我们需要将其与联邦底层的真实代谢系统 (`D-Economy`) 和记忆库 (`D-Memory`) 深度绑定。这就像生物体的“稳态 (Homeostasis)”：饥饿时觅食，健康时探索，受伤时疗愈。

## 2. 详细设计

### 2.1 实时传感器对接
`EgoEngine._sense_state` 必须执行以下真实调用：
- **EU 感知**: `Router.call("bos://economy/market/status")`，获取系统当前的整体 Nectar 负载和可用配额。
- **创伤感知**: `Router.call("bos://memory/fact/query", {"pred": "failed_with"})`，统计最近的故障节点。

### 2.2 稳态阈值模型 (Homeostasis Thresholds)
引入相对指标，而不是绝对的硬编码阈值：
- **Hunger (饥饿度)**: 当 `EU_Balance < Base_Metabolic_Rate * 24h` 时，饥饿度飙升。
- **Stress (压力值)**: 当 `failed_tasks / total_tasks > 0.1`，或 CPU 负载连续 5 分钟 > 80% 时，压力飙升。

### 2.3 后台脉冲植入 (Neural Pulse)
在 `bin/bos_daemon.py` 的常驻异步事件循环中，植入 `EgoEngine Pulse`。
- **频率**: 每隔 300 秒 (5分钟) 唤醒一次，执行一次 `spark()`。
- **资源保护**: 脉冲本身不消耗 EU，但其生成的任务将受正常经济规则约束。

## 3. 安全考虑
- **心跳过载**: 必须确保 `_sense_state` 的查询极其轻量，避免在后台循环中引发全表扫描（如对 FactGraph 的扫描应限制 `limit` 和时间范围）。
- **动机震荡**: 避免在阈值边缘反复横跳。
