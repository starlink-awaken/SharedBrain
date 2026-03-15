---
Type: Charter
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Domain: governance
Module: reports
Summary: Stability governance charter for continuous remediation of usability, quality, and architecture debt.
Keywords:
- governance
- stability
- charter
- usability
- quality
---

## 0. 形式化摘要 ≝

```logic
Document(StabilityGovernanceCharter) :
    Define(Goal)    : 定义稳定性与可用性治理专项的目标、范围、责任与持续推进方式
    Define(Scope)   : usability、quality、architecture debt、truthfulness 与 remediation cadence
□ (Charter_Operational ↔ Team_can_use_it_to_drive_continuous_stability_work)
Constraint: "[!!] Governance charters must make scope, cadence, and accountability explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 把本页作为稳定性治理专项章程来使用，优先关注治理目标、责任边界与执行节奏。
>
> **使用时机**:
> 1. 需要确认稳定性治理专项的职责和范围时
> 2. 需要让后续修复批次与治理章程保持一致时
>
> **禁止行为**:
> - 不要把章程文本直接当作完成报告；它定义的是持续机制，不是已完成清单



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
