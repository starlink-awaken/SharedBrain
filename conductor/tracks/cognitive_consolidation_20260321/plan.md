---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Cognitive Consolidation (TRK-029-CONSOLIDATE)

## Phase 1: 物理清理引擎 (Spore-GC Foundation)
### 任务 1.1: 实装 D_Excretion 清理核心
- [~] Task: 编写 `organs/D_Excretion/organs/gc_engine.py`，实现基于分数的物理删除逻辑。，实现基于分数的物理删除逻辑。
- [x] Sub-task: 对接 `FactGraph` 的新鲜度 API.
- [x] Sub-task: 编写单元测试验证删除动作的原子性.

### 任务 1.2: 能量回收逻辑
- [x] Task: 在 `D_Economy` 中增加清理操作的 EU 激励接口 (d2caf50)

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Spore-GC' (Protocol in workflow.md) (d2caf50)

## Phase 2: 语义重排序与压缩 (Reranker Pipeline)
### 任务 2.1: 实现 Hybrid Reranker
- [x] 编写 `organs/D_Execution/organs/engine/reranker.py` (3b5652e)
- [x] 对接 Ollama 的 BGE 接口与 GPT-4o 的 Ranking Prompt.
- [x] 实现根据 `estimated_eu` 的动态策略分发.

### 任务 2.2: 集成到 InferenceOracle
- [x] Task: 修改 `InferenceOracle`，在 `infer` 前注入 Reranker 过滤层 (3b5652e)

### 任务 2.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Reranker Pipeline' (Protocol in workflow.md) (3b5652e)

## Phase 3: 经验记忆闭环 (Experience Loop)
### 任务 3.1: 修复补丁逆向提炼
- [x] 增强 `AutoHealer`，在成功修复后调用 `SporeDistiller` 生成并持久化程序性记忆。 (259e1d9)
- [x] Sub-task: 实装程序性记忆存储逻辑.

### 任务 3.2: 联邦知识广播
- [ ] Task: 确保修复后的免疫事实通过 `P2PDiscovery.broadcast_facts` 全网扩散。

### 任务 3.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 3: Experience Loop' (Protocol in workflow.md) (259e1d9)

## Phase 4: 自动化触发与监控 (Autonomous Triggers)
### 任务 4.1: 联动 EgoEngine 触发
- [x] 修改 `EgoEngine` 的心跳逻辑，在 Boredom 达标时触发 D_Excretion。 (7826c68)

### 任务 4.2: 全链路回归与 TUI 可视化
- [ ] Task: 在 `bos pulse` 中增加“提炼脉冲”的动态展示。
- [x] Sub-task: 发布 `v6.1.0-COGNITIVE`.

### 任务 4.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 4: Autonomous Consolidation' (Protocol in workflow.md) (7826c68)
