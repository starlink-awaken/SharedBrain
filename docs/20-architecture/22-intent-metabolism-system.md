---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 22-intent-metabolism-system.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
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



# 🧠 意图代谢系统 (IMS) 深度解析

## 1. 架构定位
IMS (Intent Metabolism System) 位于系统 L3 层，是驱动整个数字生命体循环的“心脏”。它将抽象的用户意志转化为可被物理执行的智力粒子。

## 2. 核心组件 (Physiology)

### 2.1 IntentParticle (意图粒子)
- **定义**：系统智力的最小单位。
- **元数据**：
    - `id`: 物理唯一 ID。
    - `stage`: 生命周期阶段（Ingested, Digesting, Absorbed, Metabolizing, Synthesized, Excreted）。
    - `estimated_eu`: 代谢该粒子预计消耗的算力能量。
    - `expected_nectar`: 成功合成后产生的价值奖励。

### 2.2 IntentDigestor (意图消化器)
- **职责**：执行“意图研磨”。
- **动态研磨流程**：
    1. 接收 `raw_intent`。
    2. 调用 `CognitiveGateway` 发起智力请求。
    3. 注入 `Holographic Context` (语义插管)。
    4. 获取结构化 JSON DAG 并实例化为子粒子序列。

### 2.3 MetabolicMonitor (代谢监控器)
- **职责**：生命体征闭环。
- **结算逻辑**：当粒子进入 `synthesized` 阶段时，自动在 `D-Economy` 账本中记录 EU 支出并派发 Nectar 奖励。

## 3. 代谢生命周期 (The Loop)
1. **INGESTED (摄入)**: 意图被记录在 `tasks.db`。
2. **DIGESTING (消化)**: LLM 正在拆解任务依赖。
3. **ABSORBED (吸收)**: 通过 `CapabilityMatcher` 找到了匹配的 Role。
4. **METABOLIZING (代谢)**: 具体的 Worker 正在物理执行任务。
5. **SYNTHESIZED (合成)**: 任务成功，产出逻辑或数据。
6. **EXCRETED (排泄)**: 任务失败或因资源不足被系统丢弃。

---
*“在 B-OS 中，每一个意图都有其物理代价与价值产出。”*
