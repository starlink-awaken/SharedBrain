---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SharedBrain 全域演化 — 共同记忆、AI 自愈与资源盾 (Omni-Evolution)

## 1. Overview
本音轨是 SharedBrain 从“分布式架构”向“分布式生命体”跃迁的关键一步。我们将并行实施分布式知识同步 (CRDT)、AI 驱动的自愈闭环以及物理级资源防护，并在执行过程中持续优化底层架构。

## 2. Functional Requirements
### 2.1 分布式共同记忆 (Knowledge Sync)
- **SYNC-01**: 在 `D_Memory` 中引入 **Advanced CRDT (OR-Set/LWW)** 逻辑。
- **SYNC-02**: 对接 `D_Gateway` 的 P2P 层，实现事实 (Facts) 的跨节点自动同步。
- **SYNC-03**: 实现冲突自动解决机制，确保集群知识最终一致性。

### 2.2 真正的 AI 自愈 (LLM-Driven Healing)
- **HEAL-01**: 对接真实 LLM (通过 `D_Execution`) 分析 `MetricsOracle` 的劣化报告。
- **HEAL-02**: **SQL 自动优化**：根据慢查询日志自动建议并执行 `CREATE INDEX`。
- **HEAL-03**: **元数据自愈**：自动纠正不一致的 YAML Frontmatter。
- **HEAL-04**: **架构自省**：`D_Genesis` 提供重构建议并触发 `D_Logos` 验证。

### 2.3 物理资源盾 (Eternal Pulse - Resource Shield)
- **SHIELD_01**: 在 `BaseMembrane` 实装物理限流 (Rate Limiting)。
- **SHIELD_02**: 建立基于 EU 消耗速率的断路器 (Circuit Breaker)，防止单节点资源耗尽。

### 2.4 架构清洁度持续优化 (Cleanliness)
- **CLEAN-01**: 在开发过程中，强制执行零循环依赖 (Zero Circular Deps)。
- **CLEAN-02**: 补全核心模块的类型存根 (.pyi)，提升 Mypy 严格度。

## 3. Acceptance Criteria
- [ ] 跨节点 Facts 同步延迟 < 2s (集群环境下)。
- [ ] LLM 成功分析出至少一处 SQL 瓶颈并自动修复。
- [ ] 异常高频请求成功触发 `BaseMembrane` 限流。
- [ ] 全量回归测试通过，无新增架构违规。

## 4. Out of Scope
- 本阶段不涉及底层存储引擎从 SQLite 向分布式 DB 的物理迁移。
