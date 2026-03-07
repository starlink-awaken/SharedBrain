---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 存储统一抽象与分布式架构演进

## Phase 1: 长期架构推演与核心抽象层设计 (Architecture & DAL Abstraction)
- [x] Task: 撰写并提交存储架构重构白皮书/RFC，详细推演从单机 SQLite 走向多模态分布式的战略路径及接口设计规范。
- [~] Task: 在 `nucleus/Z-Microkernel/interfaces` 中建立统一数据访问接口 (IRelationalProvider, IKVProvider, IBlobProvider)。
- [x] Task: 建立抽象模型的防御性测试用例，确保接口对连接池、超时和基础 CRUD 进行了合理的协议约定。
- [x] Task: 编写通用的自定义异常类（如 `StorageConnectionError`, `EntityNotFoundError`），切断对特定底层库异常的依赖。
- [x] Task: Conductor - User Manual Verification 'Phase 1: 长期架构推演与核心抽象层设计' (Protocol in workflow.md)

## Phase 2: 底层驱动插件开发化 (Storage Plugin Implementations)
- [x] Task: 基于原有 `PersistenceProvider` 和 `AsyncDBQueue`，重构并开发符合新接口规范的 `SQLiteRelationalPlugin`，支持自动 Schema 同步与多实例挂载。
- [x] Task: 开发 `LocalFSBlobPlugin` 用于非结构化数据（如产物、日志缓存等）的文件系统统一调度。
- [ ] Task: 编写上述插件驱动的详细单元测试，覆盖高并发读写、锁等待（WAL 模式）、事务回滚等场景。
- [x] Task: Conductor - User Manual Verification 'Phase 2: 底层驱动插件开发化' (Protocol in workflow.md)

## Phase 3: 领域器官系统级重构 (Domain Refactoring & Migration)
- [x] Task: 重构微内核神经中枢 (`base_membrane.py`, `distributed_discovery.py`)，移除所有硬编码的物理 DB 路径，统一改为向存储中枢申请 Connection Provider。
- [x] Task: 重构 D-Memory 域 (如 `fact_graph.py`)，使用新的抽象层代替原有的原生 SQLite CTE 组装逻辑。
- [x] Task: 重构 D-Economy 域 (`energy_ledger.py`, `metabolic_lock.py`)，确保严苛的高频原子性事务能够完美兼容新的 DAL 层。
- [x] Task: 重构 D-Execution 和 D-Immunity 域相关的数据写入调用 (通过 PersistenceProvider 内部平滑迁移)。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 领域器官系统级重构' (Protocol in workflow.md)

## Phase 4: 全局联通可用与分布式健壮性验证 (E2E Readiness & Robustness)
- [x] Task: 提供数据迁移/挂载脚本，确保在启动时若发现旧结构的孤立 SQLite 文件能够平滑导入或代理接管。 (N/A, directly compatible schema)
- [x] Task: 执行 `run_all_tests` 及 P2P 多节点沙盘模拟 (`demo_p2p_swarm.py`)，深度验证在更换底盘后，跨节点事实联邦、Agent 指派等高阶层功能依旧健壮可用。
- [x] Task: 清理项目中残留的临时文件建表逻辑、冗余 `import sqlite3` 以及不一致的路径处理。
- [x] Task: Conductor - User Manual Verification 'Phase 4: 全局联通可用与分布式健壮性验证' (Protocol in workflow.md)
