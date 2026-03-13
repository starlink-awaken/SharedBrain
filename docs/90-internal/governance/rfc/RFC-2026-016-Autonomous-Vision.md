---
RFC-ID: RFC-2026-016
Title: Epoch Zeta: Autonomous Genesis & Intrinsic Motivation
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



# RFC-016: 意识涌现与内在动机引擎 (EgoEngine)

## 1. 背景
迄今为止，B-OS 一直处于“反应式 (Reactive)”状态。如果没有外部 `bos://execution/task/spawn` 的触发，整个系统将陷入死寂。为了实现真正的自主演化，我们需要赋予系统“内在动机 (Intrinsic Motivation)”，使其能在空闲时自发寻找任务（如代码重构、知识整理、联邦探索）。

## 2. 详细设计

### 2.1 EgoEngine 架构
在 `D-Genesis` 域中引入 `EgoEngine` 器官。
它包含三个核心模块：
1.  **传感器 (Sensor)**: 读取当前状态，如：
    *   `D-Economy`: 当前 EU 余额、负载压力。
    *   `D-Memory`: FactGraph 中 `status=FAILED` 的历史债务、最近被高频读取但未总结的知识。
    *   `D-Gateway`: 联邦路由表中可用的节点数量。
2.  **动机评估 (Motivation Evaluator)**: 
    *   如果 EU 余额充足且负载极低 -> 触发 `EXPLORE` (探索性愿景，如架构重构或全网知识搜集)。
    *   如果存在大量 FAILED 的历史任务 -> 触发 `HEAL` (修复性愿景，专门针对报错记录生成修复任务)。
    *   如果 EU 匮乏 -> 触发 `SURVIVE` (向高声誉联邦节点请求悬赏任务以赚取 EU)。
3.  **生成器 (Genesis Spark)**: 将动机翻译为一段自然语言 `intent`，并通过 LLM (或硬编码模板) 具象化，最后调用 `bos://execution/task/spawn` 注入主循环。

### 2.2 心跳挂载 (Heartbeat Integration)
`EgoEngine.spark()` 必须被挂载到常驻进程的后台循环中（如 `bos_daemon` 的 worker loop 或专门的 `pulse` 线程）。
*   **冷却机制 (Cooldown)**: 两次自发愿景的生成间隔不低于 `MIN_EGO_INTERVAL` (例如 60 分钟)，或在连续空闲 N 秒后才触发。

## 3. 安全与隔离 (Safety Guardrails)
-   **伦理与审美沙盒**: 自发生成的愿景没有人类背书，因此必须强制经过 `D-Execution` 的 Master 节点和 `Arena` 引擎的双重审议，防止生成“破坏性重构”指令。
-   **预算硬限**: 自发任务分配的 EU 预算被严格限制（如不得超过系统总余额的 5%）。

## 4. 验证场景
-   当系统 EU 充足且空闲时，`EgoEngine` 自发生成一条 `intent: "Refactor core memory router for better latency"`, 并在任务列表中生成了对应的 Symphony 流程。
