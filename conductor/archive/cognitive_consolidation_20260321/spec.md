---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Cognitive Consolidation (TRK-029-CONSOLIDATE)

## Overview
本专项旨在实装 SharedBrain B-OS 的高级认知清理与提炼机制。通过引入 `Spore-GC` 物理清理低价值记忆，实装支持动态切换的 `Semantic Reranker` 压缩上下文，以及将 `AutoHealer` 的修复经验固化为联邦层面的程序性记忆，全面提升系统的认知效率。

## Functional Requirements
### 1. 认知垃圾回收 (Spore-GC)
- **Hard Excretion**: 实装 `D_Excretion` 域的清理引擎，根据 `FactGraph` 中的新鲜度 (Freshness) 和重要性 (Importance) 分数，物理删除低于动态阈值的记录。
- **EU Recovery**: 清理操作应根据释放的存储空间回馈系统能量 (EU)。

### 2. 语义重排序 (Semantic Reranker)
- **Hybrid Support**: 同时支持本地轻量级 Reranker (如 BGE via Ollama) 和云端 LLM Reranker。
- **Dynamic Selection**: 根据任务的 `estimated_eu` 预算自动选择 Reranker 模式：低成本任务用本地，高价值任务用云端。
- **Window Compression**: 在 `InferenceOracle` 调用前，将检索到的上下文按照相关性分数进行排序并切断 Top-N，减少 Token 浪费。

### 3. 经验记忆强化 (Experience Reinforcement)
- **Experience Rules**: 将 `AutoHealer` 成功生成的修复补丁逆向提炼为 `D_Harvest` 的知识提取规则。
- **Procedural Memory**: 记录并存储 “指令-操作-结果” 三元组，形成可复用的技能路径。
- **Federated Sharing**: 修复后的免疫事实通过 P2P 网络同步，实现全联邦共识学习。

### 4. 提炼触发机制 (Consolidation Triggers)
- **Idle Trigger**: 当 `EgoEngine` 处于 `Boredom` (无聊) 状态超过 30 分钟时，自动启动轻量级提炼。
- **Maintenance Window**: 每日定时启动深度记忆压缩与索引优化。

## Non-Functional Requirements
- **Data Safety**: 清理操作前必须进行 CRDT 快照备份。
- **Performance**: Reranker 引入的延迟不应超过总推理时间的 15%。

## Acceptance Criteria
- [ ] 系统能物理删除分数极低的冗余事实。
- [ ] 喂给 LLM 的上下文通过 Reranker 过滤后，Token 消耗平均降低 30% 以上。
- [ ] 跨节点能感知并复用其他节点的 AutoHealer 经验。
- [ ] 闲时自动提炼逻辑通过 `bos pulse` 可视化。

## Out of Scope
- 本专项不涉及向量数据库的底层引擎更换（如从 Numpy 换成 Faiss）。
- 本专项不涉及对 `docs/archive/root_cleanup_20260428/SOUL.md` 宪法的修改。
