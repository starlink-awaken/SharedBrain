---
Type: Index
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Layer: L4
Authority: docs/AGENTS.md
Summary: Index of currently active implementation projects and execution plans.
Tags:
- implementation
- active
- index
- execution
---

## 0. 形式化摘要 ≝

```logic
Document(ActiveImplementationIndex) :
    Define(Goal)    : 为进行中的实施项目提供统一入口与状态导览
    Define(Scope)   : active 目录下的根级计划、项目目录与执行跟踪文档
□ (Active_Work_Discoverable ↔ Contributors_can_find_current_execution_artifacts_quickly)
Constraint: "[!!] Active implementation indexes must separate ongoing work from archived history"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及当前正在推进的实施计划，而不是历史归档时，优先从本页进入。
>
> **使用时机**:
> 1. 查找进行中的项目和执行计划时
> 2. 区分 active work 与 archive implementation docs 时
>
> **禁止行为**:
> - 不要把已归档或已完成项目误标为 active work

# 进行中的项目

本目录包含当前正在执行的活跃实施计划。已完成的项目已移至 [`docs/90-internal/archive/implementation/`](../../90-internal/archive/implementation/)。

## 活跃项目（目录）

| 项目 | 说明 | 关键文档 |
|------|------|---------|
| [20260302-role-worker-decoupling](20260302-role-worker-decoupling/) | 角色与 Worker 解耦架构（6 阶段） | [README](20260302-role-worker-decoupling/README.md) |
| [20260303-core-evolution](20260303-core-evolution/) | 核心演进：全息注册表、命名空间、迁移计划 | [技术设计](20260303-core-evolution/20260303-technical-design.md) |
| [20260303-role-worker-enhancement](20260303-role-worker-enhancement/) | Worker 增强：会话持久化、记忆推送、检查点管理 | [README](20260303-role-worker-enhancement/README.md) |
| [20260303-holo-swarm-evolution](20260303-holo-swarm-evolution/) | Holo-Swarm 演进方案 | [README](20260303-holo-swarm-evolution/README.md) |
| [20260311-stability-governance-program](20260311-stability-governance-program/) | 稳定性与可用性治理专项（持续修复） | [README](20260311-stability-governance-program/README.md) |

## 活跃设计文档（根目录文件）

| 文件 | 说明 |
|------|------|
| [20260303-120000-create-uri-router-enhancement-prd.md](20260303-120000-create-uri-router-enhancement-prd.md) | URI Router 增强 PRD |
| [20260304-architecture-optimization-plan.md](20260304-architecture-optimization-plan.md) | 架构优化计划 |
| [20260304-duplicate-components-resolution.md](20260304-duplicate-components-resolution.md) | 重复组件解决方案 |
| [20260304-functional-gaps-governance.md](20260304-functional-gaps-governance.md) | 功能缺口治理 |
| [20260304-headless-task-execution-plan.md](20260304-headless-task-execution-plan.md) | 无头任务执行计划 |
| [20260304-synapse-architecture-implementation.md](20260304-synapse-architecture-implementation.md) | Synapse 架构实现 |
| [20260304-universal-synapse-architecture-integration.md](20260304-universal-synapse-architecture-integration.md) | 通用 Synapse 架构集成 |
| [20260304-uri-router-enhancement.md](20260304-uri-router-enhancement.md) | URI Router 增强设计 |
| [20260311-cli-import-topology-convergence.md](20260311-cli-import-topology-convergence.md) | CLI 导入拓扑收敛切片 |
| [20260311-product-stabilization-priority-plan.md](20260311-product-stabilization-priority-plan.md) | 产品稳定性优先级执行计划 |

## 项目完成流程

当项目完成时：
1. 编写项目总结文档
2. 使用 `git mv` 将整个项目目录移动到 `docs/90-internal/archive/implementation/`
3. 更新本 README，移除已归档条目

---

**维护者**：项目经理、开发团队  
**更新频率**：每次项目状态变更时
