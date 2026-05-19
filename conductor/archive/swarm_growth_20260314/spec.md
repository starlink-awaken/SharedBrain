---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: SharedBrain 全域进阶 — 群体智能、主权审计与神经生长 (Swarm & Growth)

## 1. Overview
本音轨旨在让 SharedBrain 从“分布式系统”真正进化为“分布式智能生命体”。我们将通过联邦查询打通群体意识，通过意图审计建立主权防御，并通过自动化工具生成实现神经回路的自我生长。

## 2. Functional Requirements
### 2.1 联邦智能矩阵 (Distributed Intelligence Matrix)
- **MAT-01**: 升级 `FactGraph.federated_query` 为流式处理模式。
- **MAT-02**: 实现基于 DHT 的并行邻居查询，支持最终一致性合并。
- **MAT-03**: 建立跨节点知识缓存，减少高频重复查询的带宽开销。

### 2.2 主权盾牌审计 (Sovereign Shield Audit)
- **AUD_01**: 在 `D_Immunity` 实装“意图漂移检测” (Intent Drift Detection)。
- **AUD_02**: 联动 `D_Execution` LLM 对审计账本进行准实时语义审计。
- **AUD_03**: **复合执行动作**：一旦检测到严重偏离，触发进程阻断 (Active Blocking)、Reputation 罚分，并上报 HITL 审批。

### 2.3 神经生长回路 (Neural Growth Circuit)
- **GRO-01**: 打通 `D_Genesis` 的技能需求分析与 `D_Logos` 的代码生成引擎。
- **GRO-02**: **全自动生长逻辑**：分析任务失败模式 -> 设计新工具接口 -> 生成 Python 实现 -> 运行单元测试 -> 自动热加载。
- **GRO-03**: 建立生长日志，记录系统功能的自我演化路径。

## 3. Acceptance Criteria
- [ ] 跨节点联邦查询在 3 节点集群下成功返回聚合结果。
- [ ] 恶意修改意图的模拟 Agent 被 `Sovereign Shield` 成功识别并阻断。
- [ ] 系统能针对特定失败任务（如“缺少计算圆周率工具”）自动生成并加载可用工具。
- [ ] 100% 关键路径测试通过。

## 4. Out of Scope
- 本阶段不涉及跨广域网的极低带宽优化。
- 不涉及硬件级的 TEE (可信执行环境) 集成。
