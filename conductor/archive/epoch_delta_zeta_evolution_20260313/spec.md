---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Epoch Delta/Zeta: 运行时解耦、向量性能优化与本能动机闭环

## Overview
本音轨旨在消除 SharedBrain B-OS 的核心架构债务，并闭环愿景中的关键功能。重点包括：
1.  **内核解耦 (P0)**: 将 `D_Immunity` 和 `D_Economy` 的路由注册从 `uri_router.py` 下放到各自的 `uri_registrar.py`，实现微内核与功能域的真正运行时解耦。
2.  **性能跃迁 (P1)**: 实装 LanceDB 的 IVF-PQ 索引，解决 `D_Memory` 在大规模向量数据下的检索性能问题。
3.  **动机觉醒 (P1)**: 将系统代谢指标（EU 余额、失败频率等）真实接入 `EgoEngine`，使系统具备主动干预任务优先级的能力。
4.  **架构治理 (P2)**: 同步更新全局 `AGENTS.md` 导航体系，确保元数据与架构变动一致。

## Functional Requirements
-   **运行时路由解耦 (独立 Registrar 模式)**:
    -   在 `organs/D_Immunity/organs/` 下创建 `uri_registrar.py`。
    -   在 `organs/D_Economy/organs/` 下创建 `uri_registrar.py`。
    -   修改 `nucleus/Z-Microkernel/organs/uri_router.py`，移除对 `D_Immunity` 和 `D_Economy` 控制器的静态导入，改为动态加载。
-   **向量搜索性能优化 (IVF-PQ + 动态降级)**:
    -   集成 `sentence-transformers` 进行真实向量编码（保留 CPU fallback）。
    -   实装 LanceDB 的 `IVF-PQ` 索引策略，支持对 10k+ 数据量的快速检索。
    -   实现当数据量较小时自动降级为暴力搜索以保证 100% 精度的逻辑。
-   **本能动机闭环 (主动干预模式)**:
    -   实现 `EgoEngine` 对 `D_Economy` (EU 余额) 和 `D_Memory` (任务失败 trace) 的实时传感器接入。
    -   将动机信号（Hunger/Fear）注入 Symphony 协议，自动调整复杂任务（COMPLEX）的执行权重和重试策略。
-   **导航与元数据同步**:
    -   更新 31 个 `AGENTS.md` 文件，确保路由变动和新增组件在导航体系中可见。

## Non-Functional Requirements
-   **解耦验证**: `uri_router.py` 的静态 import 分析中不得出现任何具体的 domain 导入。
-   **性能指标**: 10k 记录的向量查询延迟降至 **50ms** 以下。
-   **兼容性**: 必须保留对非异步环境的 `StandardAdapter` 降级支持。

## Acceptance Criteria
- [ ] **AC1**: `uri_router.py` 成功通过动态 Registrar 加载 `D_Immunity` 和 `D_Economy` 路由，单元测试 `test_uri_router_modern_registration.py` 通过。
- [ ] **AC2**: 在 10,000 条 Mock 知识数据下，`bos://memory/query` 的 P95 响应时间小于 50ms。
- [ ] **AC3**: 当 EU 余额低于临界值时，提交的非紧急任务被自动标记为 `DEFERRED` 或降低优先级。
- [ ] **AC4**: 所有修改过的模块均通过 `ruff check` 且元数据审计全绿。
- [ ] **AC5**: 全局 31 个 `AGENTS.md` 文件通过 `bin/bos-dev contexts --check-all` 校验。

## Out of Scope
-   Web Dashboard 的前端实现。
-   跨节点 P2P 联邦的实际物理部署（保留在 M3 范围）。
