---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Strategic Evolution & Entropy Governance (TRK-032-STRATEGIC)

## Overview
本专项是 SharedBrain B-OS 迈向“长远战略与持续演化”的关键一步。针对极客审计中发现的工程债务与物理虚假逻辑，我们将实施深度架构解耦，实装经济域 AMM 的物理持久化，并构建一套多维度的反馈控制回路，以对抗系统长期运行产生的熵增。

## Functional Requirements
### 1. 架构深度解耦 (Dependency Pruning)
- **Nucleus Common Layer**: 创建 `nucleus/shared` 目录，将原本散落在微内核与器官间的共享逻辑（如 `BaseMembrane` 相关 Mixin、通用异常类）统一收敛。
- **Contract Interface**: 将动态导入 `__import__` 替换为显式的接口契约（Interface Contract），彻底消除循环依赖风险。

### 2. 经济域真实性加固 (Economic Reality)
- **AMM Persistence**: 建立 `data/db/core/economy_state.db`，物理存储 `AMMPool` 的储备金（Reserves）、流动性份额（LP Shares）及交易历史。
- **Atomic Settlement**: 确保所有经济交换在数据库层面具备原子性，系统重启后能完美恢复市场状态。

### 3. 熵增控制与激励回路 (Entropy Control)
- **Auto-Pruning**: 当 `EgoEngine` 的 `Boredom` 指标与资源占用同时超过阈值时，自动触发冗余 Agent 或旧知识的归档/物理清理。
- **Debt Gating**: 在 `bin/bos-dev` 中增加债务扫描钩子，若技术债评分（TODO 数量、循环引用复杂度）超过警戒线，则在非 YOLO 模式下阻断新功能的合入。
- **Periodic Refactoring**: 实现 `D_Governance` 的“定期审计计划”，由 `@Sage` 驱动对代码库的非结构化部分进行自动重构建议。

### 4. 战略反馈系统 (Strategic Feedback)
- **Metric Dashboard**: 增强 `bos status`，实时展示系统的“有序度”（Order vs Entropy）指标。

## Non-Functional Requirements
- **Stability**: 重构过程不得破坏现有的 P2P 联邦通信协议。
- **Data Integrity**: AMM 状态迁移必须有完整的日志回溯。

## Acceptance Criteria
- [ ] 系统中不再存在微内核向上层器官的显式循环引用（通过 `import-linter` 验证）。
- [ ] `bos_daemon` 重启后，`AMMPool` 的资金规模保持不变。
- [ ] 自动化清理逻辑（Auto-Pruning）在模拟环境下成功释放内存。

## Out of Scope
- 本专项不涉及对底层 DHT 路由算法的修改。
- 本专项不涉及前端 TUI 的大规模重构。
