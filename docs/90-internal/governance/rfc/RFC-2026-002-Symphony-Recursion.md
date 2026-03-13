---
RFC-ID: RFC-2026-002
Title: Symphony Protocol v2: Recursion & Resilience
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



# RFC-002: Symphony 协议 v2：递归与重议

## 1. 背景与问题
当前 Symphony 协议 (Anchoring -> Scaffolding -> Implementation -> Polishing) 是严格线性的。在处理复杂任务时，Agent 经常遇到以下问题：
- **方案失效**：在 `Implementation` 阶段发现 `Scaffolding` 设计的方案无法实现。
- **任务爆炸**：单个任务过于复杂，需要拆分为完整的子项目（新的 Symphony 流程）。
- **硬性拦截**：审计失败后，系统缺乏标准化的回溯路径。

## 2. 目标
- 支持 **嵌套 Symphony** (Recursive Symphony)。
- 引入 **显式回溯 (Rollback)** 机制，使协议支持非线性闭环。
- 允许 Agent 动态“重议 (Re-deliberation)”。

## 3. 详细设计

### 3.1 嵌套任务 (Spawn)
新增 `bos://execution/task/spawn` 接口：
- **参数**：`intent` (愿景文本), `parent_id` (父任务 ID), `inherit_workspace` (布尔值)。
- **行为**：启动一个新的 `ArterialOrchestrator.execute_symphony` 实例。

### 3.2 阶段回溯 (Rollback)
新增 `bos://execution/task/rollback` 接口：
- **参数**：`task_id`, `to_phase` (默认 "Scaffolding")。
- **行为**：重置任务的 `status`，清空 `Implementation` 阶段的部分产出，允许重新进入 `Scaffolding`。

### 3.3 状态机扩展
在 `SymphonyStateMachine` 中允许从 `Polishing` 转换回 `Scaffolding` (如果审计失败)。

## 4. 验证指标
- 成功执行一个包含“子愿景”的任务，并在父任务日志中完整展示。
- 模拟一次审计失败，触发自动回溯并成功重新完成任务。

## 5. 代谢影响
递归任务将产生级联代谢开销，需在 `D-Economy` 中增加“父子任务预算共享”逻辑（Phase 4 迭代）。
