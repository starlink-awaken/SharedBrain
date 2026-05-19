---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: World-Class Open Source Evolution (TRK-028-WORLDCLASS)

## Phase 1: 开发者体验与自举集成 (Developer Experience)
### 任务 1.1: 实装极简自举引擎
- [x] Task: 编写 `bin/bos-init` (或增强 `bos init`)，自动化环境检测、依赖安装与身份生成。 (a98e264)
- [x] Sub-task: 实现本地 Mock 推理后端，确保无 API Key 也能运行测试任务。 (a98e264)

### 任务 1.2: 完善开发者文档
- [x] Task: 建立全量 API 参考手册，自动从 `AGENTS.md` 提取路由信息。 (82daa46)

### 任务 1.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 1: Developer Experience' (Protocol in workflow.md) (82daa46)

## Phase 2: 模型适配与推理优化 (Model Layer Optimization)
### 任务 2.1: 增强型 InferenceOracle 接口
- [x] Task: 扩展 `InferenceOracle`，支持流式响应、Prompt Caching 与 Tool-Calling。 (2e15511)
- [x] Sub-task: 对接 OpenAI v1/Anthropic v1 最新 SDK 协议 (via httpx.AsyncClient)。 (2e15511)

### 任务 2.2: 本地推理加速
- [x] 为 Ollama/vLLM 提供专门 of 异步连接池保护。 (6289c57)

### 任务 2.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 2: Model Layer' (Protocol in workflow.md) (6289c57)

## Phase 3: 架构硬化与形式化扫描 (Structural Integrity)
### 任务 3.1: 状态机形式化扫描
- [x] 对 `TaskStore` 的状态流转逻辑进行单元级不变量校验 (Invariant Check). (b8f785f)
- [ ] Sub-task: 编写基于属性的测试 (Property-based Testing) 覆盖 `FederationRouter`。

### 任务 3.2: P2P 稳定性加固
- [x] 优化 DHT 节点发现逻辑，实装指数退避的种子节点重连。 (b8f785f)

### 任务 3.3: 验证
- [x] Task: Conductor - User Manual Verification 'Phase 3: Structural Integrity' (Protocol in workflow.md) (b8f785f)

## Phase 4: 集群级全场景闭环 (Enterprise Swarm)
### 任务 4.1: 全链路压力测试
- [~] 在模拟 10 节点联邦环境下，触发高并发任务调度。
- [ ] Sub-task: 验证节点下线后的任务自动重分发 (Auto-Redistribution)。

### 任务 4.2: 整体回归与结项
- [ ] Task: 运行全量 8600+ 测试，确保 100% 通过率。
- [ ] Sub-task: 发布 `v6.0.0-PROD_READY` 版本标记。

### 任务 4.3: 验证
- [ ] Task: Conductor - User Manual Verification 'Phase 4: Full Realization' (Protocol in workflow.md)
