# Implementation Plan: Epoch Zeta: 运行时解耦与认知生命周期集成演进

## Phase 1: 内核解耦与架构纯净化 (P0)
- [ ] **Task: 编写 D-Immunity/D-Economy 动态注册失败测试**
    - [ ] 创建 `tests/unit/nucleus/test_router_decoupling.py`
- [ ] **Task: 实现 Domain-Owned Registrars**
    - [ ] 在 `organs/D-Immunity/organs/uri_registrar.py` 实现注册逻辑
    - [ ] 在 `organs/D-Economy/organs/uri_registrar.py` 实现注册逻辑
- [ ] **Task: 物理移除 uri_router.py 静态依赖**
    - [ ] 修改 `nucleus/Z-Microkernel/organs/uri_router.py`，移除所有对 Domain Controller 的静态 import
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: 内核解耦' (Protocol in workflow.md)**

## Phase 2: 向量检索性能优化与记忆分级 (P1)
- [ ] **Task: 实装 LanceDB IVF-PQ 索引**
    - [ ] 更新 `D-Memory` 的检索引擎，自动应用 `IVF-PQ`
- [ ] **Task: 实现记忆“固化”与“遗忘”引擎**
    - [ ] 在 `D-Memory` 中引入 `DecayModel` 处理事实热度衰减
    - [ ] 实现 `ActiveConsolidator`
- [ ] **Task: 实现热/冷记忆分级存储**
    - [ ] 完成热数据 (LanceDB) 到冷数据 (Git-based Archive) 的自动归档链路
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: 记忆生命周期' (Protocol in workflow.md)**

## Phase 3: 本能动机（饥饿/痛感）集成闭环 (P1)
- [ ] **Task: 编写 EgoEngine 传感器联通测试**
- [ ] **Task: 实现“饥饿”与“痛感”传感器接入**
    - [ ] 将 `D-Economy` 和 `D-Memory` 的事件流实时接入 `EgoEngine`
- [ ] **Task: 动机信号注入 Symphony 执行流**
    - [ ] 修改 `ArterialOrchestrator` 实现任务权重动态调整
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: 本能动机闭环' (Protocol in workflow.md)**

## Phase 4: 分布式一致性基础与治理 (P2)
- [ ] **Task: 引入基础 CRDT 记忆同步层**
- [ ] **Task: 全局 AGENTS.md 与元数据同步**
- [ ] **Task: 最终全量回归验证**
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: 全局治理' (Protocol in workflow.md)**
