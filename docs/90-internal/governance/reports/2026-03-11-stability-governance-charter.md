---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Report
Status: ACTIVE
Layer: L4
Summary: Stability governance charter for continuous remediation of usability, quality, and architecture debt.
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



# 稳定性与可用性治理专项章程

## 目标

建立一个长期运行的治理专项，持续修复 SharedBrain 在以下四个维度的关键问题：

- 架构稳定性
- 代码质量
- 功能可用性
- 产品易用性

## 治理范围

- CLI / daemon 用户可见契约
- 测试隔离、持久化路径、全局单例、副作用线程
- 导入拓扑、静态分析阻断、兼容层退出
- 文档真实度、状态指标真实性、债务 burn-down

## 治理机制

- 每周一次 gate review
- 每个并行流必须有独立验证命令
- 高风险基础设施默认冻结新功能扩张
- 债务必须进入登记册，修复必须附证据

## 当前优先级

1. 状态和文档不要再误导用户
2. 测试环境必须和仓库脏状态隔离
3. CLI 核心路径要有真实契约测试
4. 包结构和导入体系要开始可持续收敛
