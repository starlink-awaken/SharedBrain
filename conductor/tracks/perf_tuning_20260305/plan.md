# 实施计划 (Implementation Plan): 性能调优与并发强化

## Phase 1: 存储脉轮调优 (Database & I/O Tuning) [checkpoint: 5782321]
- [x] Task: SQLite 异步写入器实装 [3ea23c5]
    - [x] 升级 `PersistenceProvider`，引入 `AsyncDBQueue` 管理写入任务。
    - [x] 为 `traces.db` 和 `ACT-metabolic.db` 应用 `PRAGMA synchronous=NORMAL` 和 `mmap_size` 优化。
- [x] Task: 索引精细化覆盖 [3ea23c5]
    - [x] 针对 `neural_traces` 的 `trace_id` 和 `timestamp` 创建复合索引。
    - [x] 针对 `eu_ledger` 的 `agent_id` 和 `task_id` 进行索引优化。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 存储脉轮调优' (Protocol in workflow.md)

## Phase 2: 核心链路异步化 (Async Microkernel) [checkpoint: 907936f]
- [x] Task: 异步路由协议改造 [3ea23c5]
    - [x] 将 `URIRouter.resolve` 和 `URIRouter.call` 升级为异步方法。
    - [x] 更新 `ExecutionCoordinator.call` 支持异步调用流。
- [x] Task: 并发信号管理 [3ea23c5]
    - [x] 优化 `BOS-URI Lock`：实装两级锁架构（asyncio.Lock + SQLite WAL），支持更高并发的非阻塞锁等待。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 核心链路异步化' (Protocol in workflow.md)

## Phase 3: 计算与执行优化 (CPU & Subprocess Efficiency) [checkpoint: ec3998e]
- [x] Task: ImmunityGuard 计算加速 [3ea23c5]
    - [x] 重构违规频次统计逻辑，使用内存 `deque` 维护滑动窗口，仅在窗口关闭时持久化。
- [x] Task: 执行层响应优化 [3ea23c5]
    - [x] 优化 `OutputReshaper`：增加“快速路径”，对长度 < 1KB 的输出直接返回，避免正则扫描。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 计算与执行优化' (Protocol in workflow.md)

## Phase 4: 极限压力验证 (Omni Stress Test)
- [x] Task: 编写全域压力测试脚本 [3ea23c5]
    - [x] 成功模拟 50+ 并发协程进行 `bos://` 密集调用 (包含 git worktree 创建、抢锁与 DB 写入)。
- [x] Task: 性能对比分析 [3ea23c5]
    - [x] 验证在高并发下 100% 数据落盘，且彻底消除 SQLite 锁冲突。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 极限压力验证' (Protocol in workflow.md)
