# 规格说明 (Specification): 性能调优与并发强化 (Performance & Concurrency Tuning)

## 1. 概述 (Overview)
随着全链路神经追踪、任务隔离沙盒和全息 TUI 面板的实装，B-OS 的核心循环压力显著增加。本 Track 旨在对系统各关键组件进行深度的性能“大手术”，通过异步化改造、数据库调优和智能缓存，确保系统在高并发任务流下依然保持极低的响应延迟和极致的稳定性。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 存储脉轮优化 (D-Memory & D-Economy DB Tuning)
- **目标**: 消除 SQLite 写入瓶颈。
- **策略**:
  - 为 `traces.db` 和 `ACT-metabolic.db` 统一实装**异步写入缓冲池 (Async Buffer Pool)**，合并小频次写入。
  - 精细化 SQLite 索引设计，针对 `trace_id` 和 `task_id` 的高频查询路径进行索引覆盖。
  - 调整 WAL 模式参数（如 `mmap_size`, `synchronous=NORMAL`）。

### 2.2 核心循环异步化 (Concurrency & Async Transition)
- **目标**: 消除 `Coordinator.call` 的同步阻塞。
- **策略**:
  - 将 `URIRouter.call` 和 `ExecutionCoordinator.call` 逐步迁移至 `async/await` 架构。
  - 引入 `SharedTaskQueue`，使用 `asyncio.Queue` 实现任务的有序分发与削峰填谷。

### 2.3 执行层瘦身 (D-Execution Subprocess Optimization)
- **目标**: 降低沙盒创建与输出重塑的 CPU 开销。
- **策略**:
  - 优化 `OutputReshaper`：对常见无害输出使用极速 Regex 快速跳过，仅对潜在错误输出触发 Local LLM。
  - 实装 `SubprocessPool` (针对非隔离简单工具)，减少频繁创建进程的系统开销。

### 2.4 免疫层零侵入性能 (D-Immunity Audit Efficiency)
- **目标**: 使安全审计对正常调用的耗时占比控制在 5% 以内。
- **策略**:
  - 优化 `ImmunityGuard` 的滑动窗口计算，使用 `deque` 或高效计数器替代频繁的 DB 聚合查询。
  - 对白名单 Agent 的 P0 级调用实装“快速通行证”逻辑。

## 3. 验收标准 (Acceptance Criteria)
- **延迟验收**: 在开启全追踪模式下，单次 `bos://tool/sys.shell/execute` 的中继耗时（非执行耗时）降低 30%。
- **并发验收**: 成功运行 `stress_test_omni.py`，模拟 50 个 Agent 并发发起代谢请求，系统无 `database is locked` 报错。
- **资源验收**: TUI 面板显示的平均 CPU 占用在闲置状态下降低 15%。

## 4. 范围外 (Out of Scope)
- 暂时不涉及对底层 Python 解释器本身的调优（如更换 PyPy）。
- 不涉及跨物理机集群的大规模负载均衡算法。
