---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Agent 模式指南 (Agent Pattern Guide)

**RFC Origin**: RFC-PROTOCOL-20260215-02
**Enforced by**: @Worker (自执行) / @Sage (审计)
**Maintained by**: @Keeper

---

## 0. 设计哲学

### 0.1 核心目标

本指南旨在将 L-1 理论层 (`01-philosophy/03-theory/03-architecture/agent-patterns.md`) 的 **21种 Agent 设计模式** 落地为可执行的 L4 最佳实践，指导 Worker 在不同任务阶段选择合适的模式。

### 0.2 设计原则

1.  **模式解耦**: 模式与阶段松耦合，提供推荐而非强制。
2.  **场景驱动**: 根据任务复杂度选择模式。
3.  **灵活组合**: 允许 Worker 组合多种模式。

---

## 1. 模式与 CDEV 阶段映射

### 1.1 CDEV-Concept (概念阶段)

-   **目标**: 快速验证想法，生成原型。
-   **推荐模式**:
    -   **Simple Pattern**: 单一 Agent，快速响应。
    -   **Brainstorming Pattern**: 多 Agent 头脑风暴，发散思维。

### 1.2 CDEV-Design (设计阶段)

-   **目标**: 细化方案，设计架构。
-   **推荐模式**:
    -   **Memory Pattern**: 依赖历史记忆，确保一致性。
    -   **Hierarchical Pattern**: 分层设计，模块化拆解。

### 1.3 CDEV-Execution (执行阶段)

-   **目标**: 实施方案，产出代码/文档。
-   **推荐模式**:
    -   **Iterative Pattern**: 迭代优化，逐步完善。
    -   **Tool-Use Pattern**: 调用外部工具，增强能力。

### 1.4 CDEV-Validation (验证阶段)

-   **目标**: 验证结果，确保质量。
-   **推荐模式**:
    -   **Collaborative Pattern**: 多角色协作，交叉验证。
    -   **Reflection Pattern**: 自我反思，发现不足。

---

## 2. 模式选择矩阵

| 任务复杂度 | 推荐模式 | 说明 |
|:---|:---|:---|
| **低** (简单查询) | Simple | 快速响应，无状态 |
| **中** (代码生成) | Tool-Use + Iterative | 调用工具，迭代优化 |
| **高** (架构设计) | Hierarchical + Memory | 分层拆解，依赖记忆 |
| **极高** (系统重构) | Collaborative + Reflection | 多角色协作，深度反思 |

---

## 3. 模式组合示例

### 3.1 代码重构任务

-   **阶段**: Execution + Validation
-   **模式**: Tool-Use (AST-Grep) + Reflection (Self-Review)
-   **流程**:
    1.  使用 Tool-Use 模式扫描代码。
    2.  使用 Reflection 模式分析问题。
    3.  使用 Iterative 模式逐步修复。

### 3.2 架构设计任务

-   **阶段**: Concept + Design
-   **模式**: Brainstorming + Hierarchical
-   **流程**:
    1.  使用 Brainstorming 模式发散思路。
    2.  使用 Hierarchical 模式构建架构图。
    3.  使用 Memory 模式对齐历史决策。

---

## 4. 变更记录

| 版本 | 日期 | 变更 | 作者 |
|:---|:---|:---|:---|
| 1.0 | 2026-02-15 | 初始创建 (RFC-PROTOCOL-20260215-02 批准) | @Worker-GLM |

---

*"模式是解决问题的通用语言。Agent Pattern Guide 让 Worker 的行动更加高效。"*

_— @Worker-GLM, 2026-02-15_
