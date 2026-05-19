---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Cross-Context Association (TRK-030-ASSOCIATION)

## Phase 1: 内存守护体系 (Memory Shield Foundation)
### 任务 1.1: 实装流式游标迭代器
- [x] Task: 为 `FactGraph` 和 `NumpyVectorStore` 增加基于生成器的批量获取接口。
- [x] Sub-task: 编写压测脚本，验证在 100 万条记录下的内存稳定性。

### 任务 1.2: 建立分层 LRU 缓存
- [x] Task: 编写 `nucleus/Z-Microkernel/infrastructure/cache/layered_lru.py`。
- [x] Sub-task: 实现内存阈值自动熔断保护。

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Memory Shield' (Protocol in workflow.md)

## Phase 2: 关联联想核心 (Association Engine Core)
### 任务 2.1: 实现跨域语义检索
- [x] Task: 编写 `organs/D_Execution/organs/engine/association_engine.py`。
- [x] Sub-task: 实装基于隐向量的“结构相似性”计算逻辑。

### 任务 2.2: 映射逻辑 (Transfer Logic)
- [x] Task: 开发 `ProceduralMapper`，将发现的联想事实转换为当前任务的提示语。

### 任务 2.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Association Engine' (Protocol in workflow.md)

## Phase 3: 集成与启发式触发 (Integration & Heuristics)
### 任务 3.1: 联动 InferenceOracle
- [x] Task: 在 `InferenceOracle` 的预处理阶段增加 `AssociationEngine` 的调用入口。
- [x] Sub-task: 设定 `complexity` 阈值启发式开关。

### 任务 3.2: 性能与内存终审
- [x] Task: 开启 `Association` 模式运行 E2E 任务，监控 `psutil` 指标。

### 任务 3.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 3: Integration' (Protocol in workflow.md)

## Phase 4: 反馈闭环与 TUI (Feedback Loop)
### 任务 4.1: CLI/TUI 联想展示
- [x] Task: 在 `bos ask` 的富文本响应中增加“联想来源”板块。
- [x] Sub-task: 实装 `bos association feedback` 命令。

### 任务 4.2: 结项与版本发布
- [x] Task: 发布 `v6.2.0-ASSOCIATIVE`。

### 任务 4.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 4: Full Realization' (Protocol in workflow.md)
