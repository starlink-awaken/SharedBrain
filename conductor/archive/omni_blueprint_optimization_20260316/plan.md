---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: SharedBrain Omni-Blueprint Realization (TRK-019-OMEGA)

## Phase 1: 物理内核加固 (Physical ## Phase 1: 物理内核加固 (Physical & Kernel Hardening) Kernel Hardening) [checkpoint: 78df4e2]
### 任务 1.1: 实装 Cgroups 资源盾
- [x] Task: 在 MetabolicMonitor 中引入真实的进程资源限制。 (358b421)
- [ ] Sub-task: 针对 Linux 实装 cgroups 控制器；针对 Darwin/Windows 实装进程优先级配额。
- [ ] Sub-task: 编写资源逃逸模拟测试，验证 MetabolicLock 的物理强制性。

### 任务 1.2: 统一推理 Oracle
- [x] Task: 合并 nucleus 与 D_Execution 的 Provider 抽象。 (f2ef575)
- [x] Sub-task: 迁移所有 Domain 至唯一的 InferenceOracle 单例。 (f2ef575)
- [x] Sub-task: 移除遗留的 Provider Mock 代码。 (f2ef575)

### 任务 1.3: 核验
- [x] Task: Conductor - User Manual Verification 'Phase 1: Physical - [ ] Task: Conductor - User Manual Verification 'Phase 1: Physical & Kernel' (Protocol in workflow.md) Kernel' (Protocol in workflow.md) (78df4e2)

## Phase 2: 分布式意识一致性 (Distributed Consistency)
### 任务 2.1: CRDT 算法深度加固
- [x] Task: 引入更鲁棒的 Lamport Clock 与 Vector Clock 复合校验逻辑。 (b0d608e)
- [x] Sub-task: 解决 FactGraph 在并发写入下的“脑裂”数据合并冲突。
- [x] Sub-task: 实现主动增量同步 (Push-Pull)，将一致性延迟降至秒级。

### 任务 2.2: 联邦压测
- [x] Task: 在真实 P2P 网络环境下运行一致性验证套件。 (b0d608e)

### 任务 2.3: 核验
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Distributed Consistency' (Protocol in workflow.md)

## Phase 3: 自主演化闭环 (Autonomous Healing)
### 任务 3.1: 自愈逻辑链路打通
- [x] Task: 对接 EgoEngine (感知) -> RefactoringEngine (补丁生成) -> GitExecutor (应用)。 (e087efe)
- [x] Sub-task: 建立“优化沙盒”，所有自动修复补丁必须在沙盒内跑通全量测试。
- [x] Sub-task: 实现“自动治理报告”系统，向 @Prime 汇总所有自主演化结果。

### 任务 3.2: 结项与回归
- [x] Task: 运行 8600+ 全量测试回归。
- [x] Sub-task: 更新 TECHNICAL_DEBT.md，销项已解决债务。

### 任务 3.3: 最终核验
- [x] Task: Conductor - User Manual Verification 'Phase 3: Autonomous Healing' (Protocol in workflow.md) (e087efe)

## Phase 4: Review Fixes
- [x] Task: Apply review suggestions d7e4fe5f2