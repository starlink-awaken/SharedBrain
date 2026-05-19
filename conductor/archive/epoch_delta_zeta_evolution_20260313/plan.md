---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Implementation Plan: Epoch Delta/Zeta: 运行时解耦、向量性能优化与本能动机闭环

## Phase 1: 运行时解耦与内核纯净化 (P0)
- [ ] **Task: 编写 D_Immunity 路由注册失败测试**
    - [ ] 创建 `tests/unit/organs/D_Immunity/test_uri_registrar.py`
- [ ] **Task: 实现 D_Immunity 路由注册下放**
    - [ ] 创建 `organs/D_Immunity/organs/uri_registrar.py`
    - [ ] 修改 `nucleus/Z-Microkernel/organs/uri_router.py` 使用动态导入
    - [ ] 验证测试通过
- [ ] **Task: 编写 D_Economy 路由注册失败测试**
    - [ ] 创建 `tests/unit/organs/D_Economy/test_uri_registrar.py`
- [ ] **Task: 实现 D_Economy 路由注册下放**
    - [ ] 创建 `organs/D_Economy/organs/uri_registrar.py`
    - [ ] 修改 `nucleus/Z-Microkernel/organs/uri_router.py` 移除静态导入
    - [ ] 验证测试通过
- [ ] **Task: 全局路由解耦回归验证**
    - [ ] 运行 `tests/unit/nucleus/Z-Microkernel/organs/test_uri_router_modern_registration.py`
    - [ ] 确保 `ruff check` 对 `uri_router.py` 的 import 规则校验全绿
- [ ] **Task: Conductor - User Manual Verification 'Phase 1: 运行时解耦' (Protocol in workflow.md)**

## Phase 2: D_Memory 向量搜索性能跃迁 (P1)
- [ ] **Task: 建立 10k 大规模数据性能基准测试**
    - [ ] 创建 `tests/benchmark/D_Memory/test_vector_performance.py`
    - [ ] 记录当前暴力搜索的 P95 延迟（预期 >100ms）
- [ ] **Task: 集成真实向量编码器 (Sentence-Transformers)**
    - [ ] 更新 `D_Memory` 的 `embedding_engine` 以支持加载 `bge-m3` 模型
    - [ ] 保留内存不足时的 CPU/零向量 fallback
- [ ] **Task: 实现 LanceDB IVF-PQ 索引与动态降级**
    - [ ] 修改 `D_Memory` 的 `vector_search` 逻辑，针对大规模集合创建 `IVF-PQ` 索引
    - [ ] 实现当记录数 < 1000 时自动降级为暴力搜索
- [ ] **Task: 性能指标验证**
    - [ ] 运行基准测试，验证 P95 延迟 < 50ms
- [ ] **Task: Conductor - User Manual Verification 'Phase 2: 向量性能优化' (Protocol in workflow.md)**

## Phase 3: EgoEngine 本能动机与主动干预闭环 (P1)
- [ ] **Task: 编写 EgoEngine 传感器接入失败测试**
    - [ ] 创建 `tests/unit/nucleus/Z-Spore/engine/test_ego_sensors.py`
    - [ ] 模拟 EU 匮乏场景，验证动机信号未产生
- [ ] **Task: 实现 D_Economy (EU) 传感器接入**
    - [ ] 在 `EgoEngine` 中订阅 `D_Economy` 的能量代谢事件流
- [ ] **Task: 实现 D_Memory (Trace) 传感器接入**
    - [ ] 在 `EgoEngine` 中订阅任务失败和异常 Trace 事件
- [ ] **Task: 主动干预逻辑接入 Symphony 协议**
    - [ ] 修改 `ArterialOrchestrator`，在任务分解前调用 `EgoEngine` 获取干预权重
    - [ ] 实现“饥饿降级”逻辑：低 EU 时自动将 COMPLEX 任务转为 DEFERRED
- [ ] **Task: 端到端行为验证**
    - [ ] 提交一个消耗巨大的 Mock 任务，观察系统是否在 EU 不足时触发干预
- [ ] **Task: Conductor - User Manual Verification 'Phase 3: 本能动机闭环' (Protocol in workflow.md)**

## Phase 4: 架构治理与元数据同步 (P2)
- [ ] **Task: 更新全局 AGENTS.md 导航文件**
    - [ ] 更新 L0-L3 共 31 个 `AGENTS.md`，反映新增的 Registrar 和性能特性
- [ ] **Task: 全量元数据审计与 lint 修复**
    - [ ] 运行 `python3 bin/metadata_audit.py --strict`
    - [ ] 运行 `ruff check . --fix`
- [ ] **Task: Final Integration Smoke Test**
    - [ ] 运行所有单元测试和集成测试，确保无回归
- [ ] **Task: Conductor - User Manual Verification 'Phase 4: 架构治理' (Protocol in workflow.md)**
