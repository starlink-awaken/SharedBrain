---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Cross-Context Association (TRK-030-ASSOCIATION)

## Overview
本专项旨在为 SharedBrain B-OS 赋予“触类旁通”的能力。系统将能够根据当前任务的特征，跨越领域（Domain）边界联想异构领域的成功经验（Procedural Memory）。同时，专项将内存安全作为 P0 优先级，通过流式迭代器和分层缓存确保在大规模联想时的系统稳定性。

## Functional Requirements
### 1. 跨语境关联引擎 (Association Engine)
- **Latent Similarity Search**: 利用向量空间检索与当前任务具备“结构相似性”但属于不同领域的事实。
- **Procedural Transfer**: 提取异构领域的 `resolved_by` 模式，并尝试将其映射到当前语境。
- **Heuristic Activation**: 仅在任务 `complexity > 0.7` 或直接上下文满足度较低时启发式触发。

### 2. 极致内存控制 (Strict Memory Control)
- **Streaming Iterators**: 联想事实的读取与处理全面采用生成器/流式模式，禁止一次性加载超过 1000 条记录。
- **分层 LRU 缓存**: 针对高频出现的“联想模式”建立内存缓存，并在达到 512MB 阈值时自动移除旧数据。
- **Vector Swap**: 当系统内存压力过大时，动态将 `NumpyVectorStore` 的非活动索引切片换出至磁盘。

### 3. 演化反馈闭环 (Feedback Loop)
- **Explicit Voting**: 在 `bos ask` 响应中展示联想来源，允许用户进行有用性投票。
- **Implicit Learning**: 对比使用联想前后的任务执行成功率，动态调整联想权重。

## Non-Functional Requirements
- **Resource Boundary**: 联想过程带来的额外内存波动必须控制在 100MB 以内。
- **EU Costing**: 跨语境联想作为高级功能，应在 `estimated_eu` 中有显式体现。

## Acceptance Criteria
- [ ] 系统能在处理“代码重构”任务时，自动联想到“免疫系统修复”的相似策略。
- [ ] 连续执行 100 次复杂联想任务后，系统 RSS 内存峰值未超过初始值的 20%。
- [ ] `bos status` 能显示当前的联想引擎负载与缓存命中率。

## Out of Scope
- 本专项不涉及对分布式 CRDT 协议层的修改。
- 本专项不涉及多模态（图像/语音）的跨语境联想。
