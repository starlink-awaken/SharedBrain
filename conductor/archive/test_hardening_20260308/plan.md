---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 测试基建加固与系统功能闭环

## Phase 1: 顶层测试沙盒与状态隔离 (Test Isolation Sandbox) [checkpoint: 6780b38]
- [x] Task: 在 `tests/conftest.py` 中创建全局 `autouse=True` 的 Fixture，动态生成并注入虚拟 `BOS_ROOT` 及标准目录结构。 f175243
- [x] Task: 实现 `reset_bos_singletons` 机制，强制重置 `SynapseRegistry`、`ExecutionCoordinator` 等核心组件的内存变量。
- [x] Task: 修复 `AsyncDBQueue` 的测试生命周期管理，确保每个测试结束时执行 `shutdown()`。 ad3dd09
- [x] Task: Conductor - User Manual Verification 'Phase 1: 顶层测试沙盒与状态隔离' (Protocol in workflow.md) 6780b38

## Phase 2: 核心功能“最后一公里”实装 (Functional Closure)
- [x] Task: 在 `organs/D_Execution/organs/intent_digestor.py` 中完整实现 `MetaEvolveEngine` 的 Vision 拆解逻辑。 577f00a
- [x] Task: 补全 `nucleus/Z-Microkernel/organs/engine/cognitive_gateway.py` 中的 AST 代码符号检索功能。
- [x] Task: 优化 `organs/D_Memory/organs/role_manager.py` 的查询索引，补全遗留的 TODO。 577f00a
- [x] Task: Conductor - User Manual Verification 'Phase 2: 核心功能“最后一公里”实装' (Protocol in workflow.md) 577f00a

## Phase 3: 脆弱用例清理与全量回归 (Cleanup & Regression)
- [x] Task: 扫描并移除各个测试文件中手动使用 `tempfile` 的冗余隔离代码，统一使用沙盒 Fixture。
- [x] Task: 解决 Pytest Collection Errors，修复 `D_Genesis` 领域中因配额超限导致的崩溃。
- [x] Task: 执行 `pytest tests/` 全量回归，确保通过率 100% 且无资源泄露告警。
- [x] Task: Conductor - User Manual Verification 'Phase 3: 脆弱用例清理与全量回归' (Protocol in workflow.md)

\n## Phase: Review Fixes\n- [x] Task: Apply review suggestions 5f8850a2c
