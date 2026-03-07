---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 全域自主演化与知识图谱强化

## Phase 1: 记忆深度层 - 结构化事实图谱 (Structured Blackboard) [checkpoint: 7d009e0]
- [x] Task: 事实图谱架构实装 [efa6d45]
    - [x] 在 `organs/D-Memory/organs/` 下实现 `fact_graph.py`。
    - [x] 创建 `fact_triples` 表，包含 `id`, `sub`, `pred`, `obj`, `metadata` (JSON)。
    - [x] 编写递归查询 (CTE) 接口，支持多层关系拉取。
- [x] Task: D-Memory 接口升级 [efa6d45]
    - [x] 将 `HoloMemory` 接入 `FactGraph`，支持从纯文本提取并存储事实。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 记忆深度层' (Protocol in workflow.md)

## Phase 2: 智能进化层 - 自主演化闭环 (Genesis Recursion) [checkpoint: ab067fc]
- [x] Task: 演化风险评估器 [7f85e46]
    - [x] 实现 `EvolutionRiskEvaluator`，根据变更文件的 ACL 深度计算 Threat Level。
- [x] Task: 演化循环引擎 [7f85e46]
    - [x] 实现 `AutonomousEvolver`：Arena 失败用例 -> LLM 生成补丁 -> @Devil 审计 -> 动态热加载/替换。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 智能进化层' (Protocol in workflow.md)

## Phase 3: 物理扩张层 - 多脑 P2P 协议 (P2P Neural Net) [checkpoint: bf6de3d]
- [x] Task: 节点能力广播 [78605fe]
    - [x] 升级 `DistributedDiscovery`，实装基于 HTTP 的心跳与能力列表 (Capabilities) 交换。
- [x] Task: 负载均衡路由器 [78605fe]
    - [x] 更新 `URIRouter` 的负载分发策略：结合节点 CPU/Memory 状态执行最优路径选择。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 物理扩张层' (Protocol in workflow.md)

## Phase 4: 全生命周期综合验证 [checkpoint: f36cd2f]
- [x] Task: 自我进化压力测试 [a69c3e1]
    - [x] 在双节点环境下启动演习，观察系统如何跨节点进行代码协同演化。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 全生命周期综合验证' (Protocol in workflow.md)
