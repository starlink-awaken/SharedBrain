---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Strategic Evolution & Entropy Governance (TRK-032-STRATEGIC)

## Phase 1: 架构手术与依赖解耦 (Decoupling)
### 任务 1.1: 建立核心公共层 (Nucleus Common)
- [x] Task: 创建 `nucleus/shared/` 目录并重构基础异常与常量。
- [x] Sub-task: 将 `BaseMembrane` 的 Mixin 逻辑迁移至 `nucleus/shared/lifecycle/`。

### 任务 1.2: 替换动态导入为显式注入
- [x] Task: 修改 `BaseMembrane`，通过依赖注入或中介者模式替换 `_load_coordinator_class`。
- [x] Sub-task: 引入 `Interface Contract` 规范各器官间的边界。

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Architectural Decoupling' (Protocol in workflow.md)

## Phase 2: 经济域状态持久化 (Persistence)
### 任务 2.1: 实装 AMM 物理存储
- [x] Task: 修改 `organs/D_Economy/organs/amm_controller.py`，接入 `SQLiteRelationalProvider`。
- [x] Sub-task: 实装 `AMMPool.save_state()` 和 `AMMPool.load_state()`。

### 任务 2.2: 交易原子性验证
- [x] Task: 编写集成测试，模拟 Swap 过程中途宕机，验证状态恢复的一致性。

### 任务 2.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Economic Reality' (Protocol in workflow.md)

## Phase 3: 熵增监控与反馈回路 (Governance)
### 任务 3.1: 实现 Debt Gating 机制
- [x] Task: 在 `bin/bos-dev` 中实装债务评分引擎。
- [x] Sub-task: 在 `D_Governance` 中增加针对高熵代码的自动驳回逻辑。

### 任务 3.2: 自动修剪 (Auto-Pruning)
- [x] Task: 联动 `EgoEngine`，实装非活跃资源（Fact/Agent）的自动归档。

### 任务 3.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 3: Entropy Governance' (Protocol in workflow.md)

## Phase 4: 战略总结与版本发布 (Evolution)
### 任务 4.1: 全域有序度仪表盘
- [x] Task: 在 `bos status` 中增加全息有序度评分。

### 任务 4.2: 结项与最终审计报告
- [x] Task: 发布 `v8.0.0-SINGULARITY-STABLE`。

### 任务 4.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 4: Full Strategic Evolution' (Protocol in workflow.md)
