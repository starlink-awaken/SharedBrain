---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: The Final Shadow Purge (TRK-033-SHADOW-PURGE)

## Overview
本 Track 是 SharedBrain B-OS 达成“绝对奇点”的最后一步。我们将彻底消除极客审计中发现的“最后阴影”：实装代码级自主演化闭环、强化物理防御盾的透明度与权限获取，并清偿 D_KnowledgeIntegration 的过时文档债。

## Functional Requirements
### 1. 深度演化闭环 (Evolution Singularity)
- **Distiller-Healer Bridge**: 增强 `SporeDistiller`，使其在扫描事实时，能够识别出“逻辑结构不一致”或“性能瓶颈”，并直接向 `AutoHealer` 发起 `HEAL_REQUEST` 脉冲。
- **Autonomous Mutation**: 实现真正的代码级变动流转，系统能够自发地重构低效的 Python 函数并完成 Pytest 验证。

### 2. 防御盾硬化与反馈 (Shield Hardening)
- **Shield Pre-flight Check**: 在 `bos daemon start` 时增加 cgroups v2 物理检测。如果权限不足，在 `bos status` 中显著标记为 "SIMULATED (Missing sudo/cgroups v2)"。
- **Immunity Doctor**: 实装 `bos immunity doctor` 命令，专门用于诊断和修复宿主机的物理资源隔离权限问题。

### 3. 清偿文档债 (Doc Debt Liquidation)
- **KI Doc Sync**: 彻底重写 `D_KnowledgeIntegration/docs/DEVELOPMENT.md`，移除所有关于 `mock_factgraph` 的过时引用，并同步最新的物理存储架构。

## Acceptance Criteria
- [ ] `SporeDistiller` 触发的一次代码重构通过了 `AutoHealer` 的 sandbox 验证并成功物理写入。
- [ ] 非 root 权限运行 `bos status` 时，能清晰看到物理隔离的受限警告。
- [ ] 全域文档中不再包含任何指向 "Mock" 逻辑的实现说明。

## Out of Scope
- 本 Track 不增加任何新的业务 Domain。
