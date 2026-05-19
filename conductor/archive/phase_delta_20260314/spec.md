---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SharedBrain 性能手术、P2P 演进与闭环自愈 (Phase Delta)

## 1. Overview
本音轨旨在将 SharedBrain 从“感官真实”推向“群体智能”与“架构自愈”。我们将通过 RCA 解决已知的性能红点，实装去中心化的 P2P 发现协议，并打通监控到演化的自动化闭环。

## 2. Functional Requirements
### 2.1 性能手术 (Performance RCA)
- **RCA-01**: 诊断并修复 `/api/huge` (999999ms) 的极端延迟。
- **RCA-02**: 优化 `/api/critical-path` 性能，目标延迟 < 500ms。
- **RCA-03**: 为 `D_Memory` 缺失索引的 SQL 查询建立优化机制。

### 2.2 P2P 发现协议 (P2P Evolution)
- **P2P-01**: 在 `D_Gateway` 中实装基于 Kademlia 算法的分布式哈希表 (DHT)。
- **P2P-02**: 支持节点自动加入、离开和路由表刷新。
- **P2P-03**: 实现跨节点的 Capability 广播。

### 2.3 闭环演化 (Self-Healing Loop)
- **EVO-01**: 对接 `MetricsOracle`，当健康分低于阈值 (80/100) 时触发警报。
- **EVO-02**: `D_Genesis` 接收警报并生成优化策略 (Strategy Generation)。
- **EVO-03**: `D_Logos` 执行策略，包括自动修复文档、更新配置或建议架构重构。

## 3. Acceptance Criteria
- [ ] `/api/huge` 延迟降至 200ms 以下。
- [ ] 多节点环境下，新加入节点可在 5s 内被全网发现。
- [ ] `MetricsOracle` 评分下降能成功触发 `D_Logos` 的 `AutoFixEngine`。
- [ ] 100% 单元测试通过率。

## 4. Out of Scope
- 本阶段暂不实现跨公网的 NAT 穿透。
- 暂不涉及前端 TUI 的大规模重构。
